#include "config.h"
#include "balance/imu_manager.h"
#include "balance/balance_task.h"
#include "motor/tb6612_driver.h"
#include "motor/odometry.h"
#include "servo/pca9685_driver.h"
#include "servo/animation.h"
#include "display/display_task.h"
#include "comm/wifi_manager.h"
#include "comm/websocket.h"
#include "comm/ble_server.h"
#include "comm/protocol.h"
#include "system/battery_monitor.h"
#include "ui/web_ui.h"
#include "audio/audio_capture.h"
#include "audio/wake_engine.h"
#include "ai/ai_service.h"
#include "ai/conversation.h"
#include "sensors/tof_sensor.h"
#include "sensors/touch_sensor.h"
#include "sensors/ir_receiver.h"
#include "charging/dock_manager.h"
#include "vision/camera_driver.h"
#include "vision/vision_task.h"
#include <esp_task_wdt.h>

IMUManager  g_imu;
TB6612      g_motors;

// ===================== FreeRTOS 任务 =====================

// 200Hz 平衡控制 (Core 1)
static void balanceTaskFunc(void*) {
    TickType_t lastWake = xTaskGetTickCount();
    const TickType_t period = pdMS_TO_TICKS(BALANCE_PERIOD_MS);
    while (true) {
        vTaskDelayUntil(&lastWake, period);
        BalanceTask::instance().run();
    }
}

// 50Hz 舵机 + 里程计 + TOF + Touch
static void servoTimerFunc(void*) {
    TickType_t lastWake = xTaskGetTickCount();
    while (true) {
        vTaskDelayUntil(&lastWake, pdMS_TO_TICKS(20));
        PCA9685Driver::instance().update();
        AnimationEngine::instance().update();
        Odometry::instance().update();
        TOFSensor::instance().update();
        TouchSensor::instance().update();
    }
}

// 30Hz 显示刷新
static void displayTaskFunc(void*) {
    while (true) {
        DisplayTask::instance().run();
        vTaskDelay(pdMS_TO_TICKS(33));
    }
}

// 20Hz 遥测推送 (WebSocket + BLE)
static void commTaskFunc(void*) {
    while (true) {
        if (WebSocketServer::instance().hasClients() ||
            BLEServerManager::instance().isConnected()) {
            JsonDocument doc(768);  // V3 expanded telemetry
            ProtocolHandler::buildTelemetry(doc);
            WebSocketServer::instance().broadcastTelemetry(doc);
            BLEServerManager::instance().notifyTelemetry(doc);
        }

        // Continuous wake word inference
        WakeEngine::instance().update();

        vTaskDelay(pdMS_TO_TICKS(TELEMETRY_MS));
    }
}

// 50Hz 对话状态机
static void conversationTaskFunc(void*) {
    while (true) {
        ConversationTask::instance().run();
        vTaskDelay(pdMS_TO_TICKS(50));
    }
}

// 10Hz 充电坞管理
static void dockTaskFunc(void*) {
    TickType_t lastWake = xTaskGetTickCount();
    while (true) {
        vTaskDelayUntil(&lastWake, pdMS_TO_TICKS(100));
        DockManager::instance().update();
        IRReceiver::instance().update();
    }
}

// 5Hz 视觉任务
static void visionTaskFunc(void*) {
    TickType_t lastWake = xTaskGetTickCount();
    while (true) {
        vTaskDelayUntil(&lastWake, pdMS_TO_TICKS(200));
        VisionTask::instance().run();
    }
}

// 1Hz 系统监控
static void monitorTaskFunc(void*) {
    while (true) {
        BatteryMonitor::instance().getVoltage();

        if (BatteryMonitor::instance().isCritical()) {
            log_w("Battery critical: %.2fV", BatteryMonitor::instance().getVoltage());
            BalanceTask::instance().setMode(BalanceMode::IDLE);
        } else if (BatteryMonitor::instance().isLow()) {
            log_w("Battery low: %.2fV", BatteryMonitor::instance().getVoltage());

            // V3: Auto-dock when battery low and idle > 10s
            if (BatteryMonitor::instance().getPercentage() <= DOCK_BAT_LOW_PCT &&
                BalanceTask::instance().mode() == BalanceMode::STAND) {
                DockManager::instance().autoDock();
            }
        }

        esp_task_wdt_reset();
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}

// ===================== Setup / Loop =====================

void setup() {
    Serial.begin(115200);
    delay(500);
    log_i("=== PenguinBot V3 v%s ===\n", FIRMWARE_VER);

    // --- 1. I2C0 ---
    Wire.begin(I2C_SDA, I2C_SCL);
    Wire.setClock(I2C_FREQ);

    // --- 2. IMU (ICM-42688-P SPI) ---
    if (!g_imu.begin()) {
        log_e("IMU init failed! Halting.");
        while (1) { delay(1000); }
    }
    g_imu.calibrate();

    // --- 3. Motor driver ---
    g_motors.begin();

    // --- 4. PCA9685 ---
    if (!PCA9685Driver::instance().begin())
        log_e("PCA9685 init failed");

    // --- 5. Battery ---
    BatteryMonitor::instance().begin();
    Odometry::instance().begin(&g_motors);

    // --- 6. TOF sensors ---
    if (!TOFSensor::instance().begin())
        log_w("TOF sensors not available — edge detection disabled");

    // --- 7. Touch sensor ---
    if (!TouchSensor::instance().begin())
        log_w("Touch sensor not available");

    // --- 8. IR receiver ---
    IRReceiver::instance().begin();

    // --- 9. Display ---
    DisplayTask::instance().begin();
    DisplayTask::instance().setExpression(Expression::NEUTRAL);

    // --- 10. Camera ---
    if (!VisionTask::instance().begin())
        log_w("Camera not available — vision disabled");

    // --- 11. Balance ---
    BalanceTask::instance().begin(&g_imu, &g_motors);

    // --- 12. Animation ---
    AnimationEngine::instance().begin();

    // --- 13. WiFi ---
    WiFiManager::instance().begin();

    // --- 14. BLE ---
    BLEServerManager::instance().begin();

    // --- 15. WebSocket ---
    WebSocketServer::instance().begin();

    // --- 16. Protocol ---
    ProtocolHandler::instance().begin();

    // --- 17. WebUI ---
    WebUI::instance().begin();

    // --- 18. Dock manager ---
    DockManager::instance().begin();

    // --- 19. Logger ---
    Logger::instance().begin();
    Logger::instance().info("PenguinBot V3 startup");

    // --- 20. Audio ---
    if (AudioCapture::instance().begin()) {
        Logger::instance().info("AudioCapture ready");
    }

    // --- 21. Wake engine ---
    WakeEngine::instance().begin();

    // --- 22. AI ---
    AIService::instance().begin();
    ConversationTask::instance().begin();

    // --- Create FreeRTOS tasks ---
    xTaskCreatePinnedToCore(balanceTaskFunc,      "balance",  4096, NULL, PRIO_BALANCE, NULL, 1);
    xTaskCreate(conversationTaskFunc, "conv",      8192, NULL, PRIO_CONVERSATION, NULL);
    xTaskCreate(servoTimerFunc,       "servo",     4096, NULL, PRIO_SERVO,   NULL);
    xTaskCreate(displayTaskFunc,      "display",   8192, NULL, PRIO_DISPLAY, NULL);
    xTaskCreate(commTaskFunc,         "comm",      12288, NULL, PRIO_COMM,   NULL);
    xTaskCreate(dockTaskFunc,         "dock",      4096, NULL, PRIO_DOCK,    NULL);
    xTaskCreate(visionTaskFunc,       "vision",    16384, NULL, PRIO_VISION, NULL);
    xTaskCreate(monitorTaskFunc,      "monitor",   2048, NULL, PRIO_MONITOR, NULL);

    esp_task_wdt_init(3, true);
    esp_task_wdt_add(NULL);

    Logger::instance().info("All 8 tasks started. IP: %s", WiFiManager::instance().getIP().c_str());
    BalanceTask::instance().setMode(BalanceMode::STAND);
}

void loop() {
    vTaskDelay(pdMS_TO_TICKS(1000));
    esp_task_wdt_reset();
}
