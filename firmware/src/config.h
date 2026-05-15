#pragma once
#include <Arduino.h>

// ============================================================
// PenguinBot V3.0 全局配置 (Custom PCB)
// ============================================================

#define BOT_NAME       "PenguinBot"
#define FIRMWARE_VER   "3.0.0"
#define PENGUINBOT_V3  1

// --- WiFi AP ---
#define WIFI_SSID_PREFIX "PenguinBot-"
#define WIFI_PASSWORD    "penguin123"

// --- 引脚定义 (V3 Custom PCB) ---

// TFT Display (SPI2 - FSPI, 不变)
#define TFT_SCLK  12
#define TFT_MOSI  11
#define TFT_DC    10
#define TFT_RST   9
#define TFT_CS    8
#define TFT_BL    13

// I2C0 (共享总线: PCA9685 + VL53L4CD×2 + OV2640 SCCB)
#define I2C_SDA   4
#define I2C_SCL   5
#define I2C_FREQ  400000

// SPI3 — ICM-42688-P IMU
#define IMU_SCLK  35
#define IMU_MOSI  36
#define IMU_MISO  37
#define IMU_CS    38
#define IMU_INT   39

// TB6612FNG 电机驱动 (PCB 板上芯片)
#define MOT_AIN1  40
#define MOT_AIN2  41
#define MOT_PWMA  42
#define MOT_BIN1  43
#define MOT_BIN2  44
#define MOT_PWMB  45
#define MOT_STBY  21

// AS5600 编码器 (不变)
#define ENC_L_A   1
#define ENC_L_B   2
#define ENC_R_A   6
#define ENC_R_B   7

// I2S 全双工音频 (不变)
#define I2S_BCK   15
#define I2S_WS    16
#define I2S_DIN   18   // INMP441 SD → ESP32
#define I2S_DOUT  17   // ESP32 → MAX98357

// 唤醒按键 (BOOT 复用)
#define PIN_WAKE_BTN 0

// VL53L4CD TOF 激光测距
#define TOF_XSHUT_L  3
#define TOF_XSHUT_R  46
#define TOF_INT_L    47
#define TOF_INT_R    48

// 电容触摸 (ESP32-S3 内置, GPIO14 与 ADC_BAT 分时)
#define TOUCH_PIN    TOUCH13

// OV2640 摄像头 (8-bit Parallel, 与部分电机/TOF/IMU 引脚分时)
#define CAM_VSYNC   33
#define CAM_HREF    34
#define CAM_PCLK    35   // 与 IMU_SCLK 分时
#define CAM_XCLK    0    // 20MHz 输出
#define CAM_D0      14   // 与 ADC_BAT/TOUCH 分时
#define CAM_D1      21   // 与 MOT_STBY 分时
#define CAM_D2      47   // 与 TOF_INT_L 分时
#define CAM_D3      48   // 与 TOF_INT_R/NeoPixel 分时
#define CAM_D4      45   // 与 MOT_PWMB 分时
#define CAM_D5      38   // 与 IMU_CS 分时
#define CAM_D6      39   // 与 IMU_INT 分时
#define CAM_D7      40   // 与 MOT_AIN1 分时

// IR 充电坞引导
#define IR_LED_TX   17
#define IR_RX       18

// 模拟输入
#define PIN_BAT_ADC  14
#define BAT_R1       10000
#define BAT_R2       10000

// NeoPixel 状态 LED
#define PIN_NEOPIXEL  48
#define NUM_PIXELS    1

// ===== I2C 地址 =====
#define PCA9685_ADDR   0x40
#define TOF_DEFAULT_ADDR 0x52
#define TOF_L_ADDR     0x54
#define TOF_R_ADDR     0x55

// PCA9685 舵机通道
#define SERVO_HEAD_YAW   0
#define SERVO_L_HIP      1
#define SERVO_L_KNEE     2
#define SERVO_R_HIP      3
#define SERVO_R_KNEE     4

#define SERVO_ANGLE_MIN   30
#define SERVO_ANGLE_MAX   150
#define SERVO_ANGLE_MID   90

// ===== ICM-42688-P IMU 参数 =====
#define IMU_SPI_HOST     SPI3_HOST
#define IMU_SPI_FREQ     24000000
#define IMU_GYRO_FS_DPS  250
#define IMU_ACCEL_FS_G   4
#define IMU_ODR_HZ       1000
#define IMU_ALPHA        0.99f   // 互补滤波 (零漂极低, 更信任陀螺)

// ===== 平衡控制 =====
#define BALANCE_HZ          200
#define BALANCE_PERIOD_MS   (1000 / BALANCE_HZ)

#define PID_ANGLE_KP_DEFAULT   45.0f   // V3 上调 (IMU 精度提升允许更高增益)
#define PID_ANGLE_KI_DEFAULT   4.0f
#define PID_ANGLE_KD_DEFAULT   0.4f
#define PID_ANGLE_ILIMIT       500.0f
#define PID_ANGLE_OLIMIT       300.0f

#define PID_RATE_KP_DEFAULT    1.0f    // V3 上调
#define PID_RATE_KI_DEFAULT    0.15f
#define PID_RATE_KD_DEFAULT    0.01f
#define PID_RATE_ILIMIT        100.0f
#define PID_RATE_OLIMIT        255.0f

// ===== TOF 防跌落 =====
#define TOF_DESK_DISTANCE    80
#define TOF_EDGE_THRESHOLD   50
#define TOF_SAMPLE_HZ        50

// ===== 电容触摸 =====
#define TOUCH_THRESHOLD       8000
#define TOUCH_FILTER_MS       7

// ===== 离线唤醒词 =====
#define WAKE_WORD_ENABLE      1
#define WAKE_WORD_THRESHOLD   0.65f
#define WAKE_LISTEN_TIMEOUT   5000

// ===== 充电坞 =====
#define DOCK_IR_FREQ          38000
#define DOCK_BAT_LOW_PCT      15
#define DOCK_APPROACH_SPEED   40
#define DOCK_ALIGN_TIMEOUT    30000
#define DOCK_CONTACT_V_THRESH 3.0f

// ===== 摄像头 =====
#define CAM_ENABLE            1
#define CAM_JPEG_QUALITY      12
#define CAM_DEFAULT_RES       FRAMESIZE_SXGA  // 800x600

// ===== BLE =====
#define BLE_DEVICE_NAME       "PenguinBot-"
#define BLE_TX_POWER          4
#define BLE_MTU               185

// ===== 电池保护 =====
#define BAT_LOW_WARN_V        6.6f
#define BAT_CRITICAL_V        6.2f
#define BAT_FULL_V            8.4f
#define BAT_EMPTY_V           6.0f
#define BAT_SAMPLE_COUNT      10

// ===== 电机 =====
#define MOTOR_PWM_MAX         255
#define MOTOR_PWM_LIMIT       180
#define MOTOR_STANDBY_MS      50
#define ENCODER_CPR           11
#define GEAR_RATIO            690.0f

// ===== 音频 =====
#define AUDIO_SAMPLE_RATE       16000
#define AUDIO_BITS_PER_SAMPLE   16
#define AUDIO_RECORD_SECS       5
#define AUDIO_BUFFER_SAMPLES    (AUDIO_SAMPLE_RATE * AUDIO_RECORD_SECS)
#define VAD_ENERGY_THRESHOLD    500
#define VAD_SILENCE_MS          1200

// ===== 日志 =====
#define LOG_BUF_SIZE            1024
#define LOG_MAX_ENTRIES         256

// ===== WebSocket =====
#define WS_PORT                 81
#define TELEMETRY_MS            50

// ===== AI 对话 =====
#define AI_STT_PROVIDER   "baidu"
#define AI_STT_URL        ""
#define AI_STT_API_KEY    ""
#define AI_LLM_PROVIDER   "deepseek"
#define AI_LLM_URL        ""
#define AI_LLM_API_KEY    ""
#define AI_LLM_MODEL      "deepseek-chat"
#define AI_SYSTEM_PROMPT  "你是一只叫 PenguinBot 的企鹅机器人，身高15厘米，桌面级轮足机器人。请用可爱、元气、简短的风格回复，每句话不超过60个字。偶尔发出企鹅叫声。"
#define AI_TTS_PROVIDER   "edge"
#define AI_TTS_URL        ""
#define AI_TTS_API_KEY    ""
#define AI_MAX_TURNS      20
#define AI_HTTP_TIMEOUT   15000
#define AI_TRIGGER_BUTTON 1
#define AI_TRIGGER_WAKE   1    // V3: 启用唤醒词触发

// ===== FreeRTOS 任务优先级 =====
#define PRIO_BALANCE       25
#define PRIO_CONVERSATION  12
#define PRIO_SERVO         10
#define PRIO_DISPLAY       8
#define PRIO_DOCK          6
#define PRIO_COMM          5
#define PRIO_VISION        4
#define PRIO_AUDIO         3
#define PRIO_MONITOR       1

// ===== NVS Keys =====
#define NVS_NS              "penguinbot"
#define NVS_KEY_ANGLE_KP    "a_kp"
#define NVS_KEY_ANGLE_KI    "a_ki"
#define NVS_KEY_ANGLE_KD    "a_kd"
#define NVS_KEY_RATE_KP     "r_kp"
#define NVS_KEY_RATE_KI     "r_ki"
#define NVS_KEY_RATE_KD     "r_kd"
#define NVS_KEY_IMU_BIAS_X  "imu_bx"
#define NVS_KEY_IMU_BIAS_Y  "imu_by"
#define NVS_KEY_IMU_BIAS_Z  "imu_bz"
#define NVS_KEY_STT_KEY     "stt_key"
#define NVS_KEY_LLM_KEY     "llm_key"
#define NVS_KEY_TTS_KEY     "tts_key"
#define NVS_KEY_LLM_URL     "llm_url"
#define NVS_KEY_SYS_PROMPT  "sys_prompt"
#define NVS_KEY_WAKE_THRESH "wk_thr"
#define NVS_KEY_DOCK_ID     "dock_id"
#define NVS_KEY_BLE_NAME    "ble_nm"
