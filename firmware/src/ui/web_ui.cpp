#include "web_ui.h"
#include "../comm/websocket.h"
#include "../comm/wifi_manager.h"
#include "../system/battery_monitor.h"
#include "../balance/balance_task.h"
#include "../sensors/tof_sensor.h"
#include "../sensors/touch_sensor.h"
#include "../charging/dock_manager.h"
#include "../vision/vision_task.h"
#include "../comm/ble_server.h"

void WebUI::begin() {
    if (!SPIFFS.begin(true)) {
        log_e("SPIFFS mount failed");
        return;
    }

    auto& server = WebSocketServer::instance().server();

    // SPIFFS static files
    server.serveStatic("/", SPIFFS, "/").setDefaultFile("index.html");

    // --- Existing APIs ---

    server.on("/api/log", HTTP_GET, [](AsyncWebServerRequest* req) {
        req->send(200, "text/plain", Logger::instance().getEntries());
    });

    server.on("/api/restart", HTTP_POST, [](AsyncWebServerRequest* req) {
        req->send(200, "application/json", "{\"ok\":true}");
        delay(100);
        ESP.restart();
    });

    // --- V3 New APIs ---

    // Camera snapshot
    server.on("/api/camera", HTTP_GET, [](AsyncWebServerRequest* req) {
        auto* frame = VisionTask::instance().lastCapture();
        if (!frame || !frame->data) {
            req->send(404, "application/json", "{\"error\":\"no frame\"}");
            return;
        }
        AsyncWebServerResponse* resp = req->beginResponse(
            200, "image/jpeg", frame->data, frame->len);
        resp->addHeader("Content-Disposition", "inline; filename=photo.jpg");
        req->send(resp);
    });

    // Trigger photo
    server.on("/api/capture", HTTP_POST, [](AsyncWebServerRequest* req) {
        VisionTask::instance().requestCapture(FRAMESIZE_SXGA);
        req->send(200, "application/json", "{\"capturing\":true}");
    });

    // Dock state
    server.on("/api/dock", HTTP_GET, [](AsyncWebServerRequest* req) {
        JsonDocument doc(128);
        doc["state"] = (int)DockManager::instance().state();
        doc["voltage"] = DockManager::instance().dockVoltage();
        doc["charging"] = DockManager::instance().isCharging();
        String out;
        serializeJson(doc, out);
        req->send(200, "application/json", out);
    });

    // Extended system info
    server.on("/api/info", HTTP_GET, [](AsyncWebServerRequest* req) {
        JsonDocument doc(256);
        doc["version"] = "3.0.0";
        doc["features"]["tof"] = true;
        doc["features"]["touch"] = true;
        doc["features"]["camera"] = CameraDriver::instance().isReady();
        doc["features"]["dock"] = true;
        doc["features"]["ble"] = true;
        doc["features"]["wake_word"] = true;
        doc["ble_connected"] = BLEServerManager::instance().isConnected();
        doc["uptime_s"] = millis() / 1000;
        String out;
        serializeJson(doc, out);
        req->send(200, "application/json", out);
    });

    // TOF raw distances
    server.on("/api/tof", HTTP_GET, [](AsyncWebServerRequest* req) {
        JsonDocument doc(64);
        doc["left"] = TOFSensor::instance().distanceLeft();
        doc["right"] = TOFSensor::instance().distanceRight();
        doc["edge"] = (int)TOFSensor::instance().state();
        String out;
        serializeJson(doc, out);
        req->send(200, "application/json", out);
    });

    // Touch sensor status
    server.on("/api/touch", HTTP_GET, [](AsyncWebServerRequest* req) {
        JsonDocument doc(48);
        doc["touching"] = TouchSensor::instance().isTouched();
        doc["gesture"] = (int)TouchSensor::instance().getGesture();
        String out;
        serializeJson(doc, out);
        req->send(200, "application/json", out);
    });

    // BLE status
    server.on("/api/ble/status", HTTP_GET, [](AsyncWebServerRequest* req) {
        JsonDocument doc(48);
        doc["connected"] = BLEServerManager::instance().isConnected();
        String out;
        serializeJson(doc, out);
        req->send(200, "application/json", out);
    });

    log_i("WebUI V3 ready: http://%s/", WiFiManager::instance().getIP().c_str());
}
