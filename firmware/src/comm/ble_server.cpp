#include "ble_server.h"
#include "../../config.h"

class BLEServerManager::ServerCallbacks : public NimBLEServerCallbacks {
    void onConnect(NimBLEServer* server) {
        BLEServerManager::instance()._connected = true;
        log_i("BLE client connected");
    }
    void onDisconnect(NimBLEServer* server) {
        BLEServerManager::instance()._connected = false;
        log_i("BLE client disconnected");
        NimBLEDevice::startAdvertising(); // Re-enable advertising
    }
};

class BLEServerManager::CommandCallbacks : public NimBLECharacteristicCallbacks {
    void onWrite(NimBLECharacteristic* chr) {
        std::string value = chr->getValue();
        if (value.empty()) return;

        JsonDocument doc(256);
        DeserializationError err = deserializeJson(doc, value);
        if (err) return;

        const char* cmd = doc["cmd"];
        if (!cmd) return;

        auto& handler = BLEServerManager::instance()._cmd_handler;
        if (handler) {
            JsonDocument params;
            if (doc["params"].is<JsonObject>()) {
                params = doc["params"].as<JsonObject>();
            }
            handler(cmd, params);
        }
    }
};

bool BLEServerManager::begin() {
    NimBLEDevice::init(BLE_DEVICE_NAME + String("XX"));  // XX = last 2 MAC digits

    // Set TX power
    NimBLEDevice::setPower((esp_power_level_t)BLE_TX_POWER);

    _server = NimBLEDevice::createServer();
    _server->setCallbacks(new ServerCallbacks());

    NimBLEService* service = _server->createService(SERVICE_UUID);

    // Telemetry characteristic (Notify, 20Hz)
    _telemetry_char = service->createCharacteristic(
        TELEMETRY_UUID,
        NIMBLE_PROPERTY::NOTIFY
    );

    // Command characteristic (Write)
    _command_char = service->createCharacteristic(
        COMMAND_UUID,
        NIMBLE_PROPERTY::WRITE
    );
    _command_char->setCallbacks(new CommandCallbacks());

    // Event characteristic (Notify)
    _event_char = service->createCharacteristic(
        EVENT_UUID,
        NIMBLE_PROPERTY::NOTIFY
    );

    // OTA characteristic (Write + Notify)
    _ota_char = service->createCharacteristic(
        OTA_UUID,
        NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::NOTIFY
    );

    service->start();

    // Advertising
    NimBLEAdvertising* adv = NimBLEDevice::getAdvertising();
    adv->addServiceUUID(SERVICE_UUID);
    adv->setScanResponse(true);
    adv->setMinPreferred(0x06);
    adv->start();

    log_i("BLE GATT server ready");
    return true;
}

void BLEServerManager::update() {
    // NimBLE handles events internally; this is for polling if needed
}

void BLEServerManager::notifyTelemetry(const JsonDocument& doc) {
    if (!_connected || !_telemetry_char) return;

    // Send compact JSON (or would use MessagePack in production)
    String output;
    serializeJson(doc, output);
    _telemetry_char->setValue((uint8_t*)output.c_str(), output.length());
    _telemetry_char->notify();
}

void BLEServerManager::notifyEvent(const char* event, const JsonDocument& data) {
    if (!_connected || !_event_char) return;

    JsonDocument ev(256);
    ev["type"] = "event";
    ev["event"] = event;
    ev["data"] = data;

    String output;
    serializeJson(ev, output);
    _event_char->setValue((uint8_t*)output.c_str(), output.length());
    _event_char->notify();
}
