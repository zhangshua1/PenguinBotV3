#pragma once
#include <Arduino.h>
#include <NimBLEDevice.h>
#include <ArduinoJson.h>
#include <functional>

class BLEServerManager {
public:
    static BLEServerManager& instance() {
        static BLEServerManager inst;
        return inst;
    }

    bool begin();
    void update();
    void notifyTelemetry(const JsonDocument& doc);
    void notifyEvent(const char* event, const JsonDocument& data);
    void onCommand(std::function<void(const char*, JsonDocument&)> handler) { _cmd_handler = handler; }
    bool isConnected() const { return _connected; }

private:
    BLEServerManager() = default;

    NimBLEServer*         _server = nullptr;
    NimBLECharacteristic* _telemetry_char = nullptr;
    NimBLECharacteristic* _command_char = nullptr;
    NimBLECharacteristic* _event_char = nullptr;
    NimBLECharacteristic* _ota_char = nullptr;
    bool _connected = false;
    std::function<void(const char*, JsonDocument&)> _cmd_handler;

    static constexpr const char* SERVICE_UUID   = "4fafc201-1fb5-459e-8fcc-c5c9c331914b";
    static constexpr const char* TELEMETRY_UUID = "beb5483e-36e1-4688-b7f5-ea07361b26a8";
    static constexpr const char* COMMAND_UUID   = "beb5483e-36e1-4688-b7f5-ea07361b26a9";
    static constexpr const char* EVENT_UUID     = "beb5483e-36e1-4688-b7f5-ea07361b26aa";
    static constexpr const char* OTA_UUID       = "beb5483e-36e1-4688-b7f5-ea07361b26ab";

    class ServerCallbacks;
    class CommandCallbacks;
};
