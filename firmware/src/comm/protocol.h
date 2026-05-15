#pragma once
#include <Arduino.h>
#include <ArduinoJson.h>
#include "websocket.h"
#include "../balance/balance_task.h"
#include "../servo/animation.h"
#include "../display/display_task.h"

class ProtocolHandler {
public:
    static ProtocolHandler& instance() {
        static ProtocolHandler inst;
        return inst;
    }
    void begin();
    void handleMessage(const char* msg);
    static void buildTelemetry(JsonDocument& doc);

private:
    ProtocolHandler() = default;

    void _cmdMove(const JsonDocument& params);
    void _cmdExpression(const JsonDocument& params);
    void _cmdServo(const JsonDocument& params);
    void _cmdServoSequence(const JsonDocument& params);
    void _cmdPidSet(const JsonDocument& params);
    void _cmdPidSave(const JsonDocument& params);
    void _cmdDisplayMode(const JsonDocument& params);
    void _cmdAnimation(const JsonDocument& params);
    void _cmdChat(const JsonDocument& params);
    void _cmdChatClear(const JsonDocument& params);
    void _cmdAIConfig(const JsonDocument& params);

    // V3 新增
    void _cmdCameraCapture(const JsonDocument& params);
    void _cmdCameraStream(const JsonDocument& params);
    void _cmdTouchConfig(const JsonDocument& params);
    void _cmdDockGo(const JsonDocument& params);
    void _cmdDockCancel(const JsonDocument& params);
    void _cmdWakeConfig(const JsonDocument& params);
    void _cmdTOFCalibrate(const JsonDocument& params);
    void _cmdBLEConfig(const JsonDocument& params);
};
