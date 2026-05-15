#include "tof_sensor.h"
#include "../../config.h"

bool TOFSensor::begin() {
    pinMode(TOF_XSHUT_L, OUTPUT);
    pinMode(TOF_XSHUT_R, OUTPUT);
    pinMode(TOF_INT_L, INPUT_PULLUP);
    pinMode(TOF_INT_R, INPUT_PULLUP);

    // Reset both
    digitalWrite(TOF_XSHUT_L, LOW);
    digitalWrite(TOF_XSHUT_R, LOW);
    delay(10);

    // Init left sensor first
    digitalWrite(TOF_XSHUT_L, HIGH);
    delay(2);
    _sensor_l.setAddress(TOF_DEFAULT_ADDR);
    if (!_sensor_l.begin()) {
        log_e("TOF LEFT init failed");
        return false;
    }
    _sensor_l.VL53L4CD_Off();
    _sensor_l.InitSensor(TOF_L_ADDR);
    _sensor_l.VL53L4CD_SetRangeTiming(20, 0);
    _sensor_l.VL53L4CD_StartRanging();

    // Then right sensor
    digitalWrite(TOF_XSHUT_R, HIGH);
    delay(2);
    _sensor_r.setAddress(TOF_DEFAULT_ADDR);
    if (!_sensor_r.begin()) {
        log_e("TOF RIGHT init failed");
        return false;
    }
    _sensor_r.VL53L4CD_Off();
    _sensor_r.InitSensor(TOF_R_ADDR);
    _sensor_r.VL53L4CD_SetRangeTiming(20, 0);
    _sensor_r.VL53L4CD_StartRanging();

    _ready = true;
    log_i("TOF sensors ready: L=0x%02X R=0x%02X", TOF_L_ADDR, TOF_R_ADDR);
    return true;
}

void TOFSensor::update() {
    if (!_ready) return;

    uint8_t ready;
    VL53L4CD_ResultData res;

    // Read left
    _sensor_l.VL53L4CD_CheckForDataReady(&ready);
    if (ready) {
        _sensor_l.VL53L4CD_GetResult(&res);
        _dist_l = res.distance_mm;
        _sensor_l.VL53L4CD_ClearInterrupt();
    }

    // Read right
    _sensor_r.VL53L4CD_CheckForDataReady(&ready);
    if (ready) {
        _sensor_r.VL53L4CD_GetResult(&res);
        _dist_r = res.distance_mm;
        _sensor_r.VL53L4CD_ClearInterrupt();
    }

    // Edge detection
    bool el = edgeDetectedLeft();
    bool er = edgeDetectedRight();
    if (el && er)       _edge_state = EdgeState::BOTH;
    else if (el)        _edge_state = EdgeState::LEFT;
    else if (er)        _edge_state = EdgeState::RIGHT;
    else                _edge_state = EdgeState::NONE;
}

void TOFSensor::recalibrateDeskDistance() {
    // Sample current distance 10 times and average
    uint32_t sum_l = 0, sum_r = 0;
    for (int i = 0; i < 10; i++) {
        uint8_t ready;
        VL53L4CD_ResultData res;
        _sensor_l.VL53L4CD_CheckForDataReady(&ready);
        if (ready) { _sensor_l.VL53L4CD_GetResult(&res); sum_l += res.distance_mm; _sensor_l.VL53L4CD_ClearInterrupt(); }
        _sensor_r.VL53L4CD_CheckForDataReady(&ready);
        if (ready) { _sensor_r.VL53L4CD_GetResult(&res); sum_r += res.distance_mm; _sensor_r.VL53L4CD_ClearInterrupt(); }
        delay(5);
    }
    log_i("TOF desk recalibrated: L=%u R=%u", (uint16_t)(sum_l / 10), (uint16_t)(sum_r / 10));
}

void TOFSensor::suspend() {
    _ready = false;
    _sensor_l.VL53L4CD_StopRanging();
    _sensor_r.VL53L4CD_StopRanging();
    digitalWrite(TOF_XSHUT_L, LOW);
    digitalWrite(TOF_XSHUT_R, LOW);
}

void TOFSensor::resume() {
    digitalWrite(TOF_XSHUT_L, HIGH);
    delay(2);
    _sensor_l.InitSensor(TOF_L_ADDR);
    _sensor_l.VL53L4CD_SetRangeTiming(20, 0);
    _sensor_l.VL53L4CD_StartRanging();

    digitalWrite(TOF_XSHUT_R, HIGH);
    delay(2);
    _sensor_r.InitSensor(TOF_R_ADDR);
    _sensor_r.VL53L4CD_SetRangeTiming(20, 0);
    _sensor_r.VL53L4CD_StartRanging();

    _ready = true;
}
