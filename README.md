# PenguinBot V3.0 — 桌面轮足机器人

> 双轮自平衡 + 企鹅形态 | ESP32-S3 定制 PCB | ICM-42688-P | TOF 防跌落 | 离线唤醒词 | 自动充电坞 | BLE App | ¥589 BOM

## V3.0 新增特性

| 特性 | V2.0 | V3.0 |
|------|------|------|
| PCB | 6 块独立模块 + 杜邦线 | 1 块定制 PCB (56×38mm 4L) |
| IMU | MPU6050 I2C | ICM-42688-P SPI (零漂 0.1°/hr) |
| 防跌落 | 无 | VL53L4CD TOF ×2 桌面边缘检测 |
| 交互 | 无触摸 | 电容触摸 "摸头杀" |
| 唤醒词 | 无 | ESP-SR 离线 "嘿企鹅" |
| 充电 | USB 手动 | 弹簧触点 + IR 引导自动充电坞 |
| 摄像头 | 无 | OV2640 200W 拍照 |
| 通信 | WiFi 仅 | WiFi + BLE GATT 手机 App |
| App | WebUI 仅 | React Native 跨平台 App |
| 成本 | ¥486 | ¥589 |

## 快速开始

```bash
# 1. 安装 PlatformIO
pip install platformio

# 2. 编译固件
cd firmware
pio run

# 3. 烧录
pio run -t upload

# 4. 上传 WebUI 到 SPIFFS
pio run -t uploadfs

# 5. 连接 PenguinBot WiFi AP
# SSID: PenguinBot-XXXX  密码: penguin123
# 浏览器打开 http://192.168.4.1
```

## V3.0 项目结构

```
PenguinBotV3/
├── firmware/                    # ESP32-S3 固件 (PlatformIO)
│   ├── platformio.ini
│   ├── src/
│   │   ├── main.cpp             # 入口 + 8 FreeRTOS 任务
│   │   ├── config.h             # V3 GPIO 重映射 + 全系统配置
│   │   ├── balance/             # 平衡控制 (ICM-42688-P SPI + 级联PID + TOF边缘)
│   │   ├── motor/               # TB6612 驱动 + AS5600 编码器 + 里程计
│   │   ├── servo/               # PCA9685 驱动 + 关键帧动画引擎
│   │   ├── display/             # ST7789 TFT 驱动 + 表情精灵 + V3 图标
│   │   ├── comm/                # WiFi AP + WebSocket + JSON + BLE GATT
│   │   ├── sensors/             # [NEW] TOF ×2 / Touch / IR 传感器
│   │   ├── audio/               # INMP441 麦克风 + ESP-SR 离线唤醒词
│   │   ├── ai/                  # AI 对话服务 + LLM 接口
│   │   ├── charging/            # [NEW] 充电坞状态机 + IR 引导
│   │   ├── vision/              # [NEW] OV2640 摄像头 + 视觉任务
│   │   ├── system/              # 电池监测 + 环形日志
│   │   └── ui/                  # SPIFFS WebUI + V3 新增 API
│   └── data/                    # V3 WebUI 静态资源
│       ├── index.html           # 7 标签页 (仪表盘/PID/舵机/移动/AI/拍照/系统)
│       ├── style.css            # TOF 仪表 / Dock 面板 / 摄像头 / BLE 样式
│       └── app.js               # JPEG 分片接收 / TOF 仪表 / Dock UI / 触摸事件
├── mechanical/                  # OpenSCAD 3D 模型 (V3 紧凑设计)
│   ├── config.scad              # V3 尺寸参数 + PCB + TOF + 摄像头 + 充电坞
│   ├── body.scad                # V3 紧凑机身 + PCB 安装柱 + TOF 窗 + 充电触点
│   ├── head.scad                # 摄像头开孔 + 触摸电极凹槽 + 排线通道
│   ├── leg.scad                 # (同 V2)
│   ├── wheel.scad               # (同 V2)
│   ├── dock.scad                # [NEW] 充电坞底座 + 引导槽 + Pogo Pin + IR 窗
│   └── assembly.scad            # V3 完整装配预览 (含 TOF/CAM/Dock)
├── app/                         # [NEW] React Native 手机 App (Expo SDK 52)
│   ├── App.tsx                  # 底部 Tab 导航 (发现/仪表盘/控制/对话/设置)
│   ├── package.json
│   ├── tsconfig.json
│   ├── store.ts                 # Zustand 状态管理
│   ├── screens/
│   │   ├── DashboardScreen.tsx  # 遥测仪表盘 + 快捷表情
│   │   ├── ControlScreen.tsx    # 虚拟 D-Pad + 速度调节 + 动作预设
│   │   ├── ChatScreen.tsx       # AI 对话界面
│   │   └── SettingsScreen.tsx   # PID/唤醒词/AI/系统设置
│   └── services/
│       └── bleService.ts        # BLE GATT 客户端 (4 通道)
├── docs/
│   └── assembly_guide.md        # 3D 打印与装配指南
├── PenguinBot-V3-Design.md      # V3.0 详细设计方案
└── PenguinBot-Complete-Design.md
```

## 硬件架构 (V3)

```
ESP32-S3 定制PCB (56×38mm 4层板)
    ├── SPI3 → ICM-42688-P (1kHz IMU, 互补滤波 α=0.99)
    ├── SPI2 → ST7789 2.0" TFT (240×320)
    ├── I2C0 → PCA9685舵机 + VL53L4CD×2 TOF (0x54/0x55)
    ├── 8-bit Parallel → OV2640 摄像头 (GPIO 分时复用)
    ├── GPIO → TB6612FNG → N20 ×2 (编码器电机)
    ├── I2S → MAX98357 → Speaker + INMP441 麦克风
    ├── Touch13 (GPIO14) → 电容触摸 "摸头杀"
    ├── IR (GPIO17 TX / GPIO18 RX) → 充电坞引导
    ├── ADC → 电池电压 + 充电触点电压检测
    ├── WiFi AP / STA → WebSocket → WebUI
    └── BLE (NimBLE) → GATT 4通道 → 手机App
```

## FreeRTOS 8 任务

| 任务 | 频率 | 核心 | 栈 | 功能 |
|------|------|------|-----|------|
| balance | 200Hz | Core 1 | 4096 | 级联PID + TOF边缘急停 |
| servo | 50Hz | — | 4096 | 舵机 + TOF + Touch 传感器 |
| comm | 20Hz | — | 12288 | WebSocket + BLE 遥测 + 唤醒词推理 |
| display | 30Hz | — | 8192 | TFT 表情 + 状态图标 |
| conversation | 50Hz | — | 8192 | AI 对话状态机 |
| dock | 10Hz | — | 4096 | 充电坞状态机 + IR 解码 |
| vision | 5Hz | — | 16384 | 摄像头拍照 + 视觉任务 |
| monitor | 1Hz | — | 2048 | 电池监控 + 低电自动回充 |

## BOM

| 类别 | V2 金额 | V3 金额 |
|------|---------|---------|
| 电子元器件 | ¥281.5 | ¥384.5 |
| 紧固件 | ¥10 | ¥9 |
| 3D 打印耗材 | ¥195 | ¥195 |
| **合计** | **¥486** | **¥589** |

详见: `PenguinBot-V3-Design.md`
