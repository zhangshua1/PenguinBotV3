#include "display_task.h"
#include "../balance/balance_task.h"
#include "../system/battery_monitor.h"
#include "../comm/ble_server.h"
#include "../charging/dock_manager.h"
#include "../vision/vision_task.h"
#include <WiFi.h>

void DisplayTask::begin() {
    DisplayDriver::instance().begin();
}

void DisplayTask::run() {
    unsigned long now = millis();
    if (now - _last_run < 33) return;
    _last_run = now;

    auto& disp = DisplayDriver::instance();

    // Update V3 icon states
    _ble_connected = BLEServerManager::instance().isConnected();
    _cam_ready = CameraDriver::instance().isReady();
    _dock_state = (uint8_t)DockManager::instance().state();

    if (_mode == DisplayMode::EXPRESSION && _dirty) {
        _dirty = false;
        disp.drawExpression(_expr);

        char ip[16] = "PenguinBot";
        if (WiFi.status() == WL_CONNECTED) {
            snprintf(ip, sizeof(ip), "%s", WiFi.localIP().toString().c_str());
        }
        disp.drawInfoOverlay(ip,
                             BatteryMonitor::instance().getPercentage(),
                             WiFi.RSSI());

    } else if (_mode == DisplayMode::DEBUG) {
        auto ts = BalanceTask::instance().getTelemetry();
        disp.drawDebugScreen(ts.angle_deg, ts.angular_velocity,
                             ts.motor_l_pwm, ts.motor_r_pwm,
                             ts.battery_v, ts.battery_pct,
                             ts.wifi_rssi, ts.uptime_s);
    }

    // V3: Status icon bar (top-right corner)
    disp.drawStatusIcons(_ble_connected, _cam_ready, _dock_state);
}

void DisplayTask::showBleIcon(bool connected)  { _ble_connected = connected; }
void DisplayTask::showDockIcon(uint8_t state)  { _dock_state = state; }
void DisplayTask::showCameraIcon(bool ready)   { _cam_ready = ready; }
