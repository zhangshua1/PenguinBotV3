#pragma once
#include <Arduino.h>
#include "st7789_driver.h"

enum class DisplayMode { EXPRESSION, DEBUG, CAMERA_PREVIEW };

class DisplayTask {
public:
    static DisplayTask& instance() {
        static DisplayTask inst;
        return inst;
    }
    void begin();
    void run();

    void setMode(DisplayMode m) { _mode = m; }
    void setExpression(Expression e) { _expr = e; _dirty = true; }
    Expression getExpression() const { return _expr; }

    void showBleIcon(bool connected);
    void showDockIcon(uint8_t state);
    void showCameraIcon(bool ready);

private:
    DisplayTask() = default;
    DisplayMode _mode = DisplayMode::EXPRESSION;
    Expression _expr = Expression::NEUTRAL;
    bool _dirty = true;
    unsigned long _last_run = 0;

    // V3 status icons
    bool _ble_connected = false;
    bool _cam_ready = false;
    uint8_t _dock_state = 0;
};
