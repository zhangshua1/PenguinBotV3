#include "camera_driver.h"
#include "../../config.h"

void CameraDriver::_defaultConfig() {
    _config.ledc_channel  = LEDC_CHANNEL_0;
    _config.ledc_timer    = LEDC_TIMER_0;
    _config.pin_d0        = CAM_D0;
    _config.pin_d1        = CAM_D1;
    _config.pin_d2        = CAM_D2;
    _config.pin_d3        = CAM_D3;
    _config.pin_d4        = CAM_D4;
    _config.pin_d5        = CAM_D5;
    _config.pin_d6        = CAM_D6;
    _config.pin_d7        = CAM_D7;
    _config.pin_xclk      = CAM_XCLK;
    _config.pin_pclk      = CAM_PCLK;
    _config.pin_vsync     = CAM_VSYNC;
    _config.pin_href      = CAM_HREF;
    _config.pin_sccb_sda  = I2C_SDA;
    _config.pin_sccb_scl  = I2C_SCL;
    _config.pin_pwdn      = -1;
    _config.pin_reset     = -1;
    _config.xclk_freq_hz  = 20000000;
    _config.pixel_format  = PIXFORMAT_JPEG;
    _config.frame_size    = CAM_DEFAULT_RES;
    _config.jpeg_quality  = CAM_JPEG_QUALITY;
    _config.fb_count      = 1;
    _config.grab_mode     = CAMERA_GRAB_WHEN_EMPTY;
}

bool CameraDriver::begin() {
    pinMode(CAM_XCLK, OUTPUT);
    digitalWrite(CAM_XCLK, LOW);

    _defaultConfig();

    esp_err_t err = esp_camera_init(&_config);
    if (err != ESP_OK) {
        log_e("Camera init failed: 0x%04X", err);
        return false;
    }

    // Put sensor in standby
    sensor_t* s = esp_camera_sensor_get();
    if (s) s->set_reg(s, 0xff, 0xff, 0x01);  // Standby

    _ready = true;
    log_i("Camera ready: OV2640 800x600 JPEG");
    return true;
}

bool CameraDriver::acquirePins() {
    if (_owns_pins) return true;

    // Stop motor outputs before reconfiguring shared GPIOs
    pinMode(CAM_D0, INPUT);   // GPIO14
    pinMode(CAM_D1, INPUT);   // GPIO21
    pinMode(CAM_D2, INPUT);   // GPIO47
    pinMode(CAM_D3, INPUT);   // GPIO48
    pinMode(CAM_D4, INPUT);   // GPIO45
    pinMode(CAM_D5, INPUT);   // GPIO38
    pinMode(CAM_D6, INPUT);   // GPIO39
    pinMode(CAM_D7, INPUT);   // GPIO40

    // Wake sensor
    sensor_t* s = esp_camera_sensor_get();
    if (s) s->set_reg(s, 0xff, 0xff, 0x00);

    _owns_pins = true;
    return true;
}

void CameraDriver::releasePins() {
    if (!_owns_pins) return;

    // Put sensor in standby
    sensor_t* s = esp_camera_sensor_get();
    if (s) s->set_reg(s, 0xff, 0xff, 0x01);

    _owns_pins = false;
}

CameraFrame CameraDriver::capture(framesize_t res, uint8_t quality) {
    CameraFrame frame;
    if (!_ready) return frame;

    bool was_owned = _owns_pins;
    if (!was_owned) acquirePins();

    // Set resolution
    sensor_t* s = esp_camera_sensor_get();
    if (s) s->set_framesize(s, res);

    // Capture
    camera_fb_t* fb = esp_camera_fb_get();
    if (fb) {
        frame.len = fb->len;
        frame.width = fb->width;
        frame.height = fb->height;
        frame.timestamp_ms = millis();
        frame.data = (uint8_t*)malloc(fb->len);
        if (frame.data) {
            memcpy(frame.data, fb->buf, fb->len);
        }
        esp_camera_fb_return(fb);
    }

    if (!was_owned) releasePins();
    return frame;
}
