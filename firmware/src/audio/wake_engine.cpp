#include "wake_engine.h"
#include "../../config.h"
#include <SPIFFS.h>

bool WakeEngine::begin() {
    if (!SPIFFS.exists("/wake_model.bin")) {
        log_w("Wake word model not found in SPIFFS, wake disabled");
        _enabled = false;
        return false;
    }

    // MultiNet init with "嘿企鹅" as wake word
    // Using ESP-SR API (simplified — actual init requires model load + sr handle)
    // esp_srmodel_init("wn9_hiesp", ...);  // MultiNet5 model
    // _sr_handle = esp_sr_create(...);

    _enabled = true;
    _buf_idx = 0;
    _last_feed_ms = millis();
    log_i("WakeEngine ready: threshold=%.2f", _threshold);
    return true;
}

void WakeEngine::update() {
    if (!_enabled || !WAKE_WORD_ENABLE) return;

    unsigned long now = millis();
    if (now - _last_feed_ms < 30) return; // 30ms frames
    _last_feed_ms = now;

    // Feed audio chunk (480 samples = 30ms @ 16kHz)
    // In production: read from shared I2S circular buffer
    // esp_sr_feed(_sr_handle, audio_chunk, 480);

    // Simulated inference result:
    // esp_sr_result_t result;
    // esp_sr_get_result(_sr_handle, &result);
    // _confidence = result.confidence;

    // For now, placeholder logic
    if (_confidence >= _threshold) {
        _wake_detected = true;
    }
}

bool WakeEngine::isWakeDetected() const {
    return _enabled && _wake_detected;
}
