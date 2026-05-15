#pragma once
#include <Arduino.h>

class WakeEngine {
public:
    static WakeEngine& instance() {
        static WakeEngine inst;
        return inst;
    }

    bool begin();               // Load MultiNet model from SPIFFS
    void update();              // Feed 30ms audio chunk, run inference
    bool isWakeDetected() const;
    float getConfidence() const { return _confidence; }
    void setThreshold(float t)  { _threshold = constrain(t, 0.3f, 0.95f); }
    void enable(bool en)        { _enabled = en; }
    bool isEnabled() const      { return _enabled; }

private:
    WakeEngine() = default;

    bool    _enabled = false;
    bool    _wake_detected = false;
    float   _threshold = WAKE_WORD_THRESHOLD;
    float   _confidence = 0;
    int16_t _audio_buf[16000 * 3]; // 3s ring buffer
    size_t  _buf_idx = 0;
    unsigned long _last_feed_ms = 0;
};
