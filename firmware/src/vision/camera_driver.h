#pragma once
#include <Arduino.h>
#include "esp_camera.h"

struct CameraFrame {
    uint8_t* data = nullptr;
    size_t   len = 0;
    uint16_t width = 0;
    uint16_t height = 0;
    uint32_t timestamp_ms = 0;
};

class CameraDriver {
public:
    static CameraDriver& instance() {
        static CameraDriver inst;
        return inst;
    }

    bool begin();                           // Init OV2640, put in standby
    CameraFrame capture(framesize_t res, uint8_t quality);
    bool acquirePins();                     // Claim shared GPIOs
    void releasePins();                     // Restore shared GPIOs
    bool isReady() const { return _ready; }

private:
    CameraDriver() = default;
    bool _ready = false;
    bool _owns_pins = false;

    camera_config_t _config;
    void _defaultConfig();
};
