#pragma once
#include <Arduino.h>
#include <driver/touch_sensor.h>

enum class TouchGesture {
    NONE,
    SINGLE_TAP,
    DOUBLE_TAP,
    LONG_PRESS,
    STROKE
};

class TouchSensor {
public:
    static TouchSensor& instance() {
        static TouchSensor inst;
        return inst;
    }

    bool begin();
    void update();       // 50Hz poll + gesture FSM
    TouchGesture getGesture();
    bool isTouched() const { return _touching; }
    void setSensitivity(float s);
    float sensitivity() const { return _sensitivity; }

private:
    TouchSensor() = default;

    uint32_t _baseline = 0;
    bool     _touching = false;
    float    _sensitivity = 1.0f;

    // Gesture FSM
    TouchGesture _last_gesture = TouchGesture::NONE;
    unsigned long _touch_start_ms = 0;
    unsigned long _last_release_ms = 0;
    unsigned long _last_tap_ms = 0;
    int _tap_count = 0;
    bool _gesture_consumed = true;
};
