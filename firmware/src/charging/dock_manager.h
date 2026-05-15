#pragma once
#include <Arduino.h>

enum class DockState {
    IDLE,
    SEARCHING,
    APPROACHING,
    DOCKING,
    CHARGING,
    CHARGED,
    ERROR,
    CANCELLED
};

class DockManager {
public:
    static DockManager& instance() {
        static DockManager inst;
        return inst;
    }

    bool begin();
    void update();        // 10Hz state machine
    bool autoDock();      // trigger from monitor (battery < 15%)
    void cancel();
    DockState state() const { return _state; }
    bool isCharging() const { return _state == DockState::CHARGING; }
    float dockVoltage() const { return _dock_voltage; }
    float dockTemp() const  { return _dock_temp; }

private:
    DockManager() = default;

    DockState _state = DockState::IDLE;
    int  _search_dir = 1;       // 1=right, -1=left
    unsigned long _state_start_ms = 0;
    unsigned long _last_ir_hit_ms = 0;
    float _dock_voltage = 0;
    float _dock_temp = 25.0f;
    uint8_t _retry_count = 0;

    void _setState(DockState s);
    bool _checkContactVoltage();
};
