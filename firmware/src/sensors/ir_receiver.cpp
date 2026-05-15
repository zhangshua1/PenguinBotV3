#include "ir_receiver.h"
#include "../../config.h"

volatile uint32_t IRReceiver::_raw_times[68];
volatile uint8_t  IRReceiver::_raw_idx = 0;
volatile uint32_t IRReceiver::_raw_start_us = 0;
volatile bool     IRReceiver::_raw_ready = false;

bool IRReceiver::begin() {
    pinMode(IR_RX, INPUT_PULLUP);
    pinMode(IR_LED_TX, OUTPUT);
    digitalWrite(IR_LED_TX, LOW);
    attachInterrupt(digitalPinToInterrupt(IR_RX), _isr, CHANGE);
    log_i("IR receiver ready");
    return true;
}

void IRAM_ATTR IRReceiver::_isr() {
    uint32_t now = micros();
    int state = digitalRead(IR_RX);

    if (state == LOW) {
        // Falling edge — start timing
        _raw_start_us = now;
    } else {
        // Rising edge — record pulse width
        uint32_t width = now - _raw_start_us;
        if (width > 2000 && _raw_idx == 0) {
            // Lead-in pulse (9ms) detected, start capture
            _raw_times[_raw_idx++] = width;
        } else if (_raw_idx > 0 && _raw_idx < 68) {
            _raw_times[_raw_idx++] = width;
            if (_raw_idx >= 67) _raw_ready = true;
        } else if (_raw_idx == 0) {
            // Spurious, ignore
        }
    }
}

void IRReceiver::_decode() {
    if (!_raw_ready) return;
    noInterrupts();
    uint32_t times[68];
    memcpy(times, (void*)_raw_times, sizeof(times));
    _raw_idx = 0;
    _raw_ready = false;
    interrupts();

    // NEC decode: 9ms lead + 4.5ms space, then 32 data bits
    if (times[0] < 8000 || times[0] > 10000) return; // Not NEC

    uint32_t value = 0;
    for (int i = 1; i <= 32; i++) {
        // After each falling edge, check pulse width
        // Short (~560us) = 0, Long (~1690us) = 1
        if (times[i] > 1000 && times[i] < 2200) {
            value = (value >> 1) | 0x80000000;
        } else if (times[i] > 300 && times[i] < 800) {
            value = value >> 1;
        } else {
            return; // Invalid
        }
    }

    _last.address = (value >> 16) & 0xFF;
    uint8_t addr_inv = (value >> 8) & 0xFF;
    _last.command = value & 0xFF;
    uint8_t cmd_inv = (value >> 24) & 0xFF;

    // Validate NEC checksum
    if (_last.address == (uint8_t)(~addr_inv) && _last.command == (uint8_t)(~cmd_inv)) {
        _last.valid = true;
        _signal_strength = map(times[0], 8000, 10000, 0, 255);
    } else {
        _last.valid = false;
    }
}

void IRReceiver::update() {
    _decode();
}

bool IRReceiver::dockBeaconDetected() const {
    return _last.valid && _last.address == 0x50;
}

void IRReceiver::reset() {
    _last.valid = false;
    _signal_strength = 0;
    noInterrupts();
    _raw_idx = 0;
    _raw_ready = false;
    interrupts();
}
