#include "imu_manager.h"
#include "../config.h"
#include <Preferences.h>

void IMUManager::_writeReg(uint8_t reg, uint8_t val) {
    _spi->beginTransaction(_spi_settings);
    digitalWrite(IMU_CS, LOW);
    _spi->transfer(reg);
    _spi->transfer(val);
    digitalWrite(IMU_CS, HIGH);
    _spi->endTransaction();
}

uint8_t IMUManager::_readReg(uint8_t reg) {
    _spi->beginTransaction(_spi_settings);
    digitalWrite(IMU_CS, LOW);
    _spi->transfer(reg | 0x80);
    uint8_t val = _spi->transfer(0x00);
    digitalWrite(IMU_CS, HIGH);
    _spi->endTransaction();
    return val;
}

void IMUManager::_readFIFO(uint8_t* buf, size_t len) {
    _spi->beginTransaction(_spi_settings);
    digitalWrite(IMU_CS, LOW);
    _spi->transfer(REG_FIFO_DATA | 0x80);
    for (size_t i = 0; i < len; i++) {
        buf[i] = _spi->transfer(0x00);
    }
    digitalWrite(IMU_CS, HIGH);
    _spi->endTransaction();
}

bool IMUManager::begin() {
    _spi = new SPIClass(FSPI);  // ESP32-S3 SPI2_HOST alias
    _spi->begin(IMU_SCLK, IMU_MISO, IMU_MOSI, IMU_CS);
    _spi_settings = SPISettings(IMU_SPI_FREQ, MSBFIRST, SPI_MODE0);

    pinMode(IMU_CS, OUTPUT);
    digitalWrite(IMU_CS, HIGH);
    pinMode(IMU_INT, INPUT_PULLUP);

    delay(10);

    uint8_t whoami = _readReg(REG_WHO_AM_I);
    if (whoami != WHO_AM_I_EXPECTED) {
        log_e("ICM-42688-P not found: 0x%02X (expected 0x%02X)", whoami, WHO_AM_I_EXPECTED);
        return false;
    }

    // Soft reset
    _writeReg(REG_DEVICE_CONFIG, 0x01);
    delay(50);

    // Power on all sensors, gyro low-noise mode
    _writeReg(REG_PWR_MGMT0, 0x0F);
    delay(10);

    // Gyro: ±250dps, ODR=1kHz
    _writeReg(REG_GYRO_CONFIG0, 0x06);
    // Accel: ±4g, ODR=1kHz
    _writeReg(REG_ACCEL_CONFIG0, 0x06);
    // Anti-alias filter BW ~44Hz
    _writeReg(REG_GYRO_ACCEL_CONFIG0, 0x00);

    // FIFO stream-to-FIFO mode
    _writeReg(REG_FIFO_CONFIG, 0x40);

    // INT1: data ready interrupt
    _writeReg(REG_INT_CONFIG, 0x03);

    log_i("ICM-42688-P ready via SPI @ %d MHz", IMU_SPI_FREQ / 1000000);
    return true;
}

void IMUManager::calibrate(unsigned samples, unsigned delay_ms) {
    log_i("Calibrating ICM-42688-P (%u samples)...", samples);
    float sum_x = 0, sum_y = 0, sum_z = 0;

    // Flush FIFO
    for (int i = 0; i < 5; i++) {
        uint8_t hi = _readReg(REG_FIFO_COUNTH);
        uint8_t lo = _readReg(REG_FIFO_COUNTH + 1);
        uint16_t cnt = ((uint16_t)hi << 8) | lo;
        if (cnt > 0) {
            uint8_t buf[16];
            for (int j = 0; j < min((int)cnt, 8); j++) _readFIFO(buf, 16);
        }
        delay(1);
    }

    for (unsigned i = 0; i < samples; i++) {
        uint8_t hi = _readReg(REG_FIFO_COUNTH);
        uint8_t lo = _readReg(REG_FIFO_COUNTH + 1);
        uint16_t cnt = ((uint16_t)hi << 8) | lo;

        if (cnt > 0) {
            uint8_t buf[16];
            _readFIFO(buf, 16);
            int16_t gx = _toInt16(buf[7], buf[8]);
            int16_t gy = _toInt16(buf[9], buf[10]);
            int16_t gz = _toInt16(buf[11], buf[12]);
            sum_x += gx * _gyro_lsb;
            sum_y += gy * _gyro_lsb;
            sum_z += gz * _gyro_lsb;
        }
        delay(delay_ms);
    }

    _gyro_bias_x = sum_x / samples;
    _gyro_bias_y = sum_y / samples;
    _gyro_bias_z = sum_z / samples;

    // Persist
    Preferences prefs;
    prefs.begin(NVS_NS, false);
    prefs.putFloat(NVS_KEY_IMU_BIAS_X, _gyro_bias_x);
    prefs.putFloat(NVS_KEY_IMU_BIAS_Y, _gyro_bias_y);
    prefs.putFloat(NVS_KEY_IMU_BIAS_Z, _gyro_bias_z);
    prefs.end();

    _calibrated = true;
    log_i("Calibrated: gyro_bias=(%.4f, %.4f, %.4f) deg/s", _gyro_bias_x, _gyro_bias_y, _gyro_bias_z);
}

IMUData IMUManager::read() {
    IMUData data = {};
    unsigned long now = micros();
    float dt = _last_us ? (now - _last_us) / 1e6f : 0.005f;
    _last_us = now;

    int16_t ax = 0, ay = 0, az = 0, gx = 0, gy = 0, gz = 0;
    bool got = false;

    for (int retry = 0; retry < 3; retry++) {
        uint8_t hi = _readReg(REG_FIFO_COUNTH);
        uint8_t lo = _readReg(REG_FIFO_COUNTH + 1);
        if ((((uint16_t)hi << 8) | lo) > 0) {
            uint8_t buf[16];
            _readFIFO(buf, 16);
            ax = _toInt16(buf[1], buf[2]);
            ay = _toInt16(buf[3], buf[4]);
            az = _toInt16(buf[5], buf[6]);
            gx = _toInt16(buf[7], buf[8]);
            gy = _toInt16(buf[9], buf[10]);
            gz = _toInt16(buf[11], buf[12]);
            got = true;
            break;
        }
        delayMicroseconds(100);
    }

    if (!got) {
        data.pitch = _pitch_accel;
        data.roll  = _roll_accel;
        data.ts_us = now;
        return data;
    }

    data.gyro_x = gx * _gyro_lsb - _gyro_bias_x;
    data.gyro_y = gy * _gyro_lsb - _gyro_bias_y;
    data.gyro_z = gz * _gyro_lsb - _gyro_bias_z;
    data.accel_x = ax * _accel_lsb;
    data.accel_y = ay * _accel_lsb;
    data.accel_z = az * _accel_lsb;

    float accel_pitch = atan2(-data.accel_x, sqrt(data.accel_y * data.accel_y + data.accel_z * data.accel_z)) * 180.0f / M_PI;
    float accel_roll  = atan2(data.accel_y, data.accel_z) * 180.0f / M_PI;

    _pitch_accel = IMU_ALPHA * (_pitch_accel + data.gyro_y * dt) + (1.0f - IMU_ALPHA) * accel_pitch;
    _roll_accel  = IMU_ALPHA * (_roll_accel + data.gyro_x * dt) + (1.0f - IMU_ALPHA) * accel_roll;

    data.pitch = _pitch_accel;
    data.roll  = _roll_accel;
    data.temp_c = 25.0f;
    data.ts_us = now;
    return data;
}

float IMUManager::readGyroY() {
    uint8_t hi = _readReg(0x28);
    uint8_t lo = _readReg(0x29);
    return _toInt16(hi, lo) * _gyro_lsb - _gyro_bias_y;
}
