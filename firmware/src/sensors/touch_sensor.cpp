#include "touch_sensor.h"
#include "../../config.h"

bool TouchSensor::begin() {
    touch_pad_init();
    touch_pad_set_voltage(TOUCH_HVOLT_2V7, TOUCH_LVOLT_0V5, TOUCH_HVOLT_ATTEN_1V);
    touch_pad_config(TOUCH_PIN);

    // Sample baseline (10 readings)
    _baseline = 0;
    for (int i = 0; i < 10; i++) {
        uint32_t val;
        touch_pad_read_raw_data(TOUCH_PIN, &val);
        _baseline += val;
        delay(2);
    }
    _baseline /= 10;

    _touching = false;
    _last_gesture = TouchGesture::NONE;
    _gesture_consumed = true;
    log_i("Touch sensor ready, baseline=%u", _baseline);
    return true;
}

void TouchSensor::update() {
    uint32_t raw;
    touch_pad_read_raw_data(TOUCH_PIN, &raw);

    uint32_t threshold = (uint32_t)(TOUCH_THRESHOLD / _sensitivity);
    bool now_touching = (_baseline - raw) > threshold;

    unsigned long now = millis();

    if (now_touching && !_touching) {
        // Touch start
        _touch_start_ms = now;
        _touching = true;
    } else if (!now_touching && _touching) {
        // Touch end
        _touching = false;
        unsigned long duration = now - _touch_start_ms;

        if (duration < 300) {
            // Short tap
            _tap_count++;
            if (_tap_count == 1) {
                _last_tap_ms = now;
            } else if (_tap_count >= 2 && (now - _last_tap_ms) < 600) {
                _last_gesture = TouchGesture::DOUBLE_TAP;
                _gesture_consumed = false;
                _tap_count = 0;
            }
        } else if (duration >= 1500) {
            _last_gesture = TouchGesture::LONG_PRESS;
            _gesture_consumed = false;
            _tap_count = 0;
        }
        _last_release_ms = now;
    }

    // Check for single tap (if not consumed and no double tap within 600ms)
    if (_tap_count == 1 && (now - _last_tap_ms) > 600) {
        _last_gesture = TouchGesture::SINGLE_TAP;
        _gesture_consumed = false;
        _tap_count = 0;
    }

    // Detect stroke pattern (>2 touches/sec sustained)
    if (_tap_count >= 3 && (now - _last_tap_ms) < 400) {
        _last_gesture = TouchGesture::STROKE;
        _gesture_consumed = false;
        _tap_count = 0;
    }
}

TouchGesture TouchSensor::getGesture() {
    if (_gesture_consumed) return TouchGesture::NONE;
    _gesture_consumed = true;
    return _last_gesture;
}

void TouchSensor::setSensitivity(float s) {
    _sensitivity = constrain(s, 0.3f, 3.0f);
}
