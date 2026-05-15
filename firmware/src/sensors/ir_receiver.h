#pragma once
#include <Arduino.h>

struct IRBeaconData {
    uint8_t address;
    uint8_t command;
    bool    valid;
};

class IRReceiver {
public:
    static IRReceiver& instance() {
        static IRReceiver inst;
        return inst;
    }

    bool begin();
    void update();
    IRBeaconData lastBeacon() const { return _last; }
    uint8_t signalStrength() const { return _signal_strength; }
    bool dockBeaconDetected() const;
    void reset();

private:
    IRReceiver() = default;

    IRBeaconData _last = {0, 0, false};
    uint8_t      _signal_strength = 0;

    // ISR-captured pulse timing (in microseconds)
    static volatile uint32_t _raw_times[68];
    static volatile uint8_t  _raw_idx;
    static volatile uint32_t _raw_start_us;
    static volatile bool     _raw_ready;

    static void IRAM_ATTR _isr();
    void _decode();
};
