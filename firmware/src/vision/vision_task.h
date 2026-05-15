#pragma once
#include <Arduino.h>
#include "camera_driver.h"

class VisionTask {
public:
    static VisionTask& instance() {
        static VisionTask inst;
        return inst;
    }

    bool begin();
    void run();                       // 5Hz tick
    bool requestCapture(uint16_t res);
    CameraFrame* lastCapture();
    bool capturePending() const { return _capture_pending; }

private:
    VisionTask() = default;

    bool _capture_pending = false;
    framesize_t _requested_res = FRAMESIZE_SXGA;
    CameraFrame _last_frame;
};
