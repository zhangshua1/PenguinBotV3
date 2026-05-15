#pragma once
#include <Arduino.h>
#include <SPI.h>

struct IMUData {
    float pitch;          // 俯仰角 (度), 正=前倾
    float roll;           // 横滚角 (度)
    float gyro_y;         // Y轴角速度 (deg/s), 正=向前倾倒
    float gyro_x;         // X轴角速度
    float gyro_z;         // Z轴角速度
    float accel_x;
    float accel_y;
    float accel_z;
    float temp_c;         // 温度 (摄氏度)
    unsigned long ts_us;  // 时间戳 (微秒)
};

class IMUManager {
public:
    bool begin();
    void calibrate(unsigned samples = 200, unsigned delay_ms = 1);

    IMUData read();
    float readGyroY();

    bool isCalibrated() const { return _calibrated; }
    float getGyroBiasY() const { return _gyro_bias_y; }

private:
    // ICM-42688-P register map (Bank 0)
    static constexpr uint8_t REG_DEVICE_CONFIG  = 0x11;
    static constexpr uint8_t REG_INT_CONFIG     = 0x14;
    static constexpr uint8_t REG_FIFO_CONFIG    = 0x16;
    static constexpr uint8_t REG_PWR_MGMT0      = 0x4E;
    static constexpr uint8_t REG_GYRO_CONFIG0   = 0x4F;
    static constexpr uint8_t REG_ACCEL_CONFIG0  = 0x50;
    static constexpr uint8_t REG_GYRO_ACCEL_CONFIG0 = 0x52;
    static constexpr uint8_t REG_FIFO_COUNTH    = 0x2E;
    static constexpr uint8_t REG_FIFO_DATA      = 0x30;
    static constexpr uint8_t REG_WHO_AM_I       = 0x75;
    static constexpr uint8_t REG_BANK_SEL       = 0x76;
    static constexpr uint8_t REG_INT_SOURCE0    = 0x65;
    static constexpr uint8_t REG_TEMP_DATA1     = 0x1D;

    static constexpr uint8_t WHO_AM_I_EXPECTED  = 0x47;

    void _writeReg(uint8_t reg, uint8_t val);
    uint8_t _readReg(uint8_t reg);
    void _readFIFO(uint8_t* buf, size_t len);
    void _selectBank(uint8_t bank);
    int16_t _toInt16(uint8_t hi, uint8_t lo) { return (int16_t)(((uint16_t)hi << 8) | lo); }

    SPIClass* _spi = nullptr;
    SPISettings _spi_settings;

    float _gyro_bias_y = 0;
    float _gyro_bias_x = 0;
    float _gyro_bias_z = 0;
    float _accel_bias_x = 0;
    float _accel_bias_y = 0;
    float _accel_bias_z = 0;
    bool  _calibrated = false;

    static constexpr float IMU_ALPHA = 0.99f;
    float _pitch_accel = 0;
    float _roll_accel  = 0;
    unsigned long _last_us = 0;

    // Scale factors
    float _gyro_lsb = 0.007629f;   // ±250dps → 250/32768
    float _accel_lsb = 0.000122f;  // ±4g → 4/32768
};
