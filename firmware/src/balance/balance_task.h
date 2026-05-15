#pragma once
#include "../config.h"
#include "imu_manager.h"
#include "pid_controller.h"
#include "../motor/tb6612_driver.h"

struct TelemetrySnapshot {
    float angle_deg;
    float angular_velocity;
    float angle_target;
    int16_t motor_l_pwm;
    int16_t motor_r_pwm;
    float   motor_l_rpm;
    float   motor_r_rpm;
    float   battery_v;
    uint8_t battery_pct;
    uint8_t servo_pos[5];
    float   pid_angle_kp, pid_angle_ki, pid_angle_kd;
    float   pid_rate_kp,  pid_rate_ki,  pid_rate_kd;
    uint32_t uptime_s;
    int8_t   wifi_rssi;
    uint32_t free_heap;
    float    cpu_temp_c;
    // V3 新增
    uint16_t tof_dist_l;
    uint16_t tof_dist_r;
    uint8_t  tof_edge_state;
};

enum class BalanceMode {
    IDLE,
    CALIBRATE,
    STAND,
    MOVE,
    FALL,
    ERROR
};

struct MoveCommand {
    bool  active = false;
    float forward_speed = 0;
    float turn_rate = 0;
    unsigned long issued_at = 0;
    unsigned long duration_ms = 0;
    bool  edge_escape = false;  // V3: TOF 边缘避险标志
};

class BalanceTask {
public:
    static BalanceTask& instance() {
        static BalanceTask inst;
        return inst;
    }

    bool begin(IMUManager* imu, TB6612* motors);
    void run();

    void setMode(BalanceMode m);
    BalanceMode mode() const { return _mode; }

    void move(float speed, float turn, unsigned long duration_ms = 0);
    void stop();

    void setAnglePid(const PIDParams& p);
    void setRatePid(const PIDParams& p);

    TelemetrySnapshot getTelemetry();

    float getPitch() const { return _current_pitch; }
    bool  isBalancing() const { return _mode == BalanceMode::STAND || _mode == BalanceMode::MOVE; }

private:
    BalanceTask() = default;
    IMUManager* _imu = nullptr;
    TB6612*     _motors = nullptr;

    CascadePID  _pid;
    BalanceMode _mode = BalanceMode::IDLE;
    MoveCommand _move_cmd;

    float _current_pitch = 0;
    float _current_gyro_y = 0;
    float _angle_setpoint = 0;
    unsigned long _last_balance_us = 0;

    static constexpr float FALL_ANGLE = 45.0f;
    unsigned long _fall_start_ms = 0;

    void _doEdgeEscape();
};
