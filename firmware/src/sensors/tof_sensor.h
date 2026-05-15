#pragma once
#include <Arduino.h>
#include <VL53L4CD.h>

class TOFSensor {
public:
    enum class EdgeState { NONE, LEFT, RIGHT, BOTH };

    static TOFSensor& instance() {
        static TOFSensor inst;
        return inst;
    }

    bool begin();
    void update();   // 50Hz

    uint16_t distanceLeft()  const { return _dist_l; }
    uint16_t distanceRight() const { return _dist_r; }
    bool edgeDetectedLeft()  const { return _dist_l > TOF_DESK_DISTANCE + TOF_EDGE_THRESHOLD; }
    bool edgeDetectedRight() const { return _dist_r > TOF_DESK_DISTANCE + TOF_EDGE_THRESHOLD; }
    EdgeState state() const { return _edge_state; }
    void recalibrateDeskDistance();

    // GPIO pin control for camera time-sharing
    void suspend();   // XSHUT both LOW before camera
    void resume();    // XSHUT both HIGH after camera

private:
    TOFSensor() = default;

    VL53L4CD _sensor_l;
    VL53L4CD _sensor_r;
    uint16_t _dist_l = 0;
    uint16_t _dist_r = 0;
    EdgeState _edge_state = EdgeState::NONE;
    bool _ready = false;
};
