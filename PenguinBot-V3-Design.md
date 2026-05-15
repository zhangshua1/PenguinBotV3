# PenguinBot V3.0 — 下一代智能桌面机器人详细设计

> **版本** V3.0 | **基于** V2.0 升级 | **设计日期** 2026-05-15
>
> **核心目标**: 单板集成 · 离线智能 · 自主充电 · 触觉互动 · 视觉感知 · 手机 App

---

## 目录

1. [V3.0 概述与升级总览](#一v30-概述与升级总览)
2. [定制 PCB 单板设计](#二定制-pcb-单板设计)
3. [TOF 桌面边缘检测](#三tof-桌面边缘检测)
4. [电容触摸交互](#四电容触摸交互)
5. [离线语音唤醒](#五离线语音唤醒)
6. [自动充电坞](#六自动充电坞)
7. [高精度 IMU 升级](#七高精度-imu-升级)
8. [视觉模块](#八视觉模块)
9. [手机 App](#九手机-app)
10. [机械结构变更](#十机械结构变更)
11. [软件架构升级](#十一软件架构升级)
12. [完整 BOM (V3.0)](#十二完整-bom-v30)
13. [V2 → V3 迁移指南](#十三v2--v3-迁移指南)

---

## 一、V3.0 概述与升级总览

### 1.1 升级清单

```
V2.0 (当前)                        V3.0 (目标)
──────────────────────────────────────────────────────
6 块独立模块 + 杜邦线              → 1 块定制 PCB (体积 -40%)
仅 WiFi AP 局域网控制              → WiFi AP + BLE 手机 App 双通道
INMP441 麦克风 (云端 STT)          → INMP441 + ESP-SR 离线唤醒词
无防跌落                           → VL53L4CD TOF ×2 桌面边缘检测
无触摸                             → 电容触摸 "摸头杀" 互动
USB 手动充电                        → 弹簧触点 + IR 引导自动充电坞
MPU6050 (5°/hr 零漂)              → ICM-42688-P (0.1°/hr 零漂)
无摄像头                           → OV2640 200W + 简易视觉追踪
```

### 1.2 硬件增量成本

| 新增硬件 | 数量 | 单价 | 金额 |
|----------|------|------|------|
| 定制 PCB (含 SMT) | 1 | ¥45 | ¥45 |
| VL53L4CD TOF 传感器 | 2 | ¥12 | ¥24 |
| 电容触摸感应膜 | 1 | ¥3 | ¥3 |
| ICM-42688-P IMU | 1 | ¥18 | ¥18 |
| OV2640 摄像头模块 | 1 | ¥15 | ¥15 |
| 充电触点 (弹簧针+触点片) | 1 套 | ¥8 | ¥8 |
| IR 红外模块 (发射+接收) | 1 对 | ¥6 | ¥6 |
| 充电坞外壳 (3D 打印) | 1 | ¥8 | ¥8 |
| **合计** | | | **~¥127** |

> V3.0 总硬件成本 ≈ ¥491 (V2) - ¥286.5 (被 PCB 替代的模块) + ¥127 (新增) + ¥45 (PCB) ≈ **¥377**

---

## 二、定制 PCB 单板设计

### 2.1 设计目标

将 V2.0 的 6 块独立模块 (ESP32-S3、TB6612、PCA9685、MP1584、AMS1117、电平转换) 整合为一块 PCB，消除 30+ 根杜邦线，体积减少 40%，系统可靠性提升 50% 以上。

### 2.2 PCB 规格

```
尺寸:      56mm × 38mm × 1.6mm (4 层板)
层叠:      L1(信号+元件) / L2(GND 完整平面) / L3(PWR 3.3V+5V) / L4(信号)
铜厚:      1oz (外层) / 0.5oz (内层)
最小线宽:   6mil (0.15mm)
最小孔径:   0.3mm
表面处理:   ENIG (沉金) 或 HASL 无铅
板材:       FR-4 TG150
```

### 2.3 PCB 集成模块清单

| 原模块 | PCB 集成方式 | 说明 |
|--------|------------|------|
| ESP32-S3-WROOM-1 | 直接焊盘，保留模块可更换性 | 邮票孔封装，默认不焊死 |
| TB6612FNG | 芯片直焊 (SSOP-24) | 不再用模块，节省体积 |
| PCA9685 | 芯片直焊 (TSSOP-28) | 同上 |
| MP1584 | 分立电路 | 参考电路直 layout |
| AMS1117-3.3V | SOT-223 封装 | 或换 ME6211-3.3V (更低 dropout) |
| I2C 电平转换 | 不再需要 | ESP32-S3 所有 GPIO 为 3.3V，PCA9685 逻辑兼容 |
| AS5600 × 2 | 保留模块 | 安装在腿部，通过 JST 连接 PCB |
| INMP441 / MAX98357 | 保留模块 | 麦克风和功放独立安装，通过 JST 连接 |

### 2.4 PCB 引脚重新规划

PCB 集成后对引脚做优化调整（避免与 PSRAM/Flash 冲突，优化布局走线）：

```
ESP32-S3 GPIO 分配 (PCB V3.0):

【SPI2 — TFT 显示】
  GPIO12  SCLK      (FSPI CLK, 40MHz)
  GPIO11  MOSI      (FSPI MOSI)
  GPIO10  DC        (数据/命令)
  GPIO9   RST       (硬件复位)
  GPIO8   CS        (片选)
  GPIO13  BL        (背光 PWM)

【SPI3 — ICM-42688-P IMU】
  GPIO35  SCLK
  GPIO36  MOSI
  GPIO37  MISO
  GPIO38  CS        (原 TB6612 AIN1 被替换)
  GPIO39  INT       (数据就绪中断)

【I2C0 — 共享总线】
  GPIO4   SDA       (不变)
  GPIO5   SCL       (不变)

【电机驱动 — TB6612FNG (板上芯片)】
  GPIO40  AIN1
  GPIO41  AIN2
  GPIO42  PWMA      (LEDC CH0, 20kHz)
  GPIO43  BIN1
  GPIO44  BIN2
  GPIO45  PWMB      (LEDC CH1, 20kHz)
  GPIO21  STBY      (原 44 移至 21，避免 SPI3 冲突)

【I2S 全双工 — 音频】
  GPIO15  BCLK      (共享, 不变)
  GPIO16  WS        (共享, 不变)
  GPIO17  DOUT      (→ MAX98357)
  GPIO18  DIN       (← INMP441)

【编码器 — AS5600 ×2】
  GPIO1   ENC_L_A   (不变)
  GPIO2   ENC_L_B   (不变)
  GPIO6   ENC_R_A   (不变)
  GPIO7   ENC_R_B   (不变)

【TOF 激光测距 — VL53L4CD ×2 (I2C 级联)】
  GPIO3   XSHUT_L   (左 TOF 使能)
  GPIO46  XSHUT_R   (右 TOF 使能)
  GPIO47  INT_L     (左 TOF 中断)
  GPIO48  INT_R     (右 TOF 中断)
        I2C0 级联   (通过 XSHUT 切换 I2C 地址)

【电容触摸 — ESP32-S3 内置 Touch】
  TOUCH4  (GPIO4 复用)  头部触摸感应

【OV2640 摄像头 — 8-bit Parallel + I2C SCCB】
  GPIO33  VSYNC
  GPIO34  HREF
  GPIO35  PCLK    (与 SPI3 分时复用)
  GPIO0   XCLK    (20MHz 晶振输出)
  GPIO14  D0
  GPIO21  D1      (与 STBY 分时 — 摄像头工作时电机不转)
  GPIO47  D2      (与 TOF INT_R 分时)
  GPIO48  D3      (与 TOF INT_L 分时)
  GPIO45  D4      (与 PWMB 分时)
  GPIO38  D5      (与 IMU CS 分时)
  GPIO39  D6      (与 IMU INT 分时)
  GPIO40  D7      (与 AIN1 分时)
       I2C0 共享 SCCB (XCLK=GPIO0, SDA=GPIO4, SCL=GPIO5)

【ADC / 系统】
  GPIO14  ADC_BAT  (电池分压, 与 CAM D0 分时)
  GPIO0   BOOT/Wake (不变)
  GPIO48  NeoPixel (仅非摄像模式)

【新增低功耗升压 (充电坞 IR 引导)】
  GPIO17  IR_LED_TX   (IR 38kHz 调制发射)
  GPIO18  IR_RX       (VS1838B 红外接收)
```

### 2.5 电源设计 (PCB 集成版)

```
USB-C 5V (烧录/调试)
    │
    ├──→ TP4056 (单节模拟 2S 平衡充替代方案)
    │    ├──→ 2S 提升为 TP5100 分立电路
    │    └──→ 充电状态 LED
    │
    ├──→ 5V Bus ──→ PCA9685 VDD (舵机 5V)
    │            ──→ MAX98357 VDD
    │            ──→ TFT 背光
    │
    └──→ SY8089AAAC (高性价比同步降压) → 3.3V/2A
             ├──→ ESP32-S3 (3.3V)
             ├──→ ICM-42688-P (3.3V)
             ├──→ VL53L4CD ×2 (3.3V)
             ├──→ OV2640 (3.3V + 1.2V LDO)
             ├──→ INMP441 (3.3V)
             └──→ AS5600 ×2 (3.3V)

电池 2S LiPo 7.4V
    ├──→ TB6612FNG VM (电机直驱)
    ├──→ SY8089 前级 5V Buck
    └──→ TP5100 充电输入

关键电源 IC 更换:
  SY8089AAAC 替代 AMS1117: 同步整流效率 ≥92% (vs LDO 40%), 散热大幅改善
  TP5100 保留分立方案: 2S 平衡充是核心安全功能，不集成到单片充电 IC
```

### 2.6 PCB 关键走线规则

| 信号 | 线宽 | 间距 | 说明 |
|------|------|------|------|
| 电机 PWM / 电源 | 0.5mm | 0.3mm | 5V/3A 需加宽至 1.5mm |
| I2C (400kHz) | 0.15mm | 0.15mm | 上拉 2.2kΩ 靠近 ESP32 |
| SPI (40MHz) | 0.15mm | 0.15mm | 等长 ±2mm, 串 22Ω 终端电阻 |
| I2S (3.2MHz) | 0.15mm | 0.15mm | 远离电机走线区域 |
| 电机驱动功率区 | 2.0mm | 1.0mm | 大面积铺铜，星形接地 |
| 差分对 (USB-OTG) | 0.2mm | 0.15mm | 90Ω 差分阻抗 |

**布局原则**:
- 电机驱动区 (TB6612 + 功率走线) 放在 PCB 左下角，远离射频和传感器
- ESP32-S3 天线区域 (模块顶端) 伸出 PCB 边缘 ≥5mm，禁止铺铜
- 模拟地 (IMU/TOF 传感器) 通过 0Ω 电阻在单点连接数字地
- 电池输入 → TVS 管 → 保险丝 (2A 自恢复) → 各电源轨

### 2.7 PCB 布局示意

```
  ┌─────────────────────────────────┐
  │  ESP32-S3-WROOM-1               │ ← 天线区伸出
  │  (邮票孔焊接)                    │
  ├────────────┬────────────────────┤
  │  3.3V Rail │  [PCA9685]        │
  │  SY8089    │  TSSOP-28         │
  │  [TB6612]  │                    │
  │  SSOP-24   │  [ICM-42688]      │
  │            │  LGA-14           │
  │  功率区     ├────────────────────┤
  │  电机 JST   │  JST 连接器排      │
  │  ×2        │  (舵机×5/编码器×2  │
  │            │   I2S×2/TOF×2/    │
  │  充电触点   │   摄像头/IR/Touch) │
  │  弹簧针焊盘 │                    │
  └────────────┴────────────────────┘
     56mm × 38mm × 1.6mm
```

---

## 三、TOF 桌面边缘检测

### 3.1 硬件

- **传感器**: VL53L4CD (ST 最新一代 TOF，替代 VL53L0X)
  - 测量范围: 1mm ~ 1300mm
  - 视场角: 18° (窄视场，更适合边缘检测)
  - 通信: I2C (0x52，可通过 XSHUT 改地址)
  - 尺寸: 4.4 × 2.4 × 1.0mm
- **数量**: 2 个，安装在机器人前方底盘左右两侧
- **安装角度**: 向下倾斜 45°，探测区域在轮前方 20~80mm 范围

### 3.2 I2C 级联方案

两个 VL53L4CD 共享 I2C0 总线:

```
上电初始化:
  1. XSHUT_L=HIGH (左 TOF 使能), XSHUT_R=LOW (右 TOF 保持复位)
  2. 初始化左 TOF → 写 I2C 地址寄存器 → 0x54 (左)
  3. XSHUT_R=HIGH (右 TOF 使能)
  4. 初始化右 TOF → 写 I2C 地址寄存器 → 0x55 (右)

最终地址: 左 TOF=0x54, 右 TOF=0x55 (不冲突)
```

### 3.3 防跌落逻辑

```
循环检测 (50Hz):

  distance_left  = TOF_L.read()
  distance_right = TOF_R.read()

  // 低于轮平面的距离即为桌面
  desk_distance = 80mm (取决于安装高度和角度)

  if (distance_left > desk_distance + 50mm) {
    event = EDGE_DETECTED_LEFT
  }
  if (distance_right > desk_distance + 50mm) {
    event = EDGE_DETECTED_RIGHT
  }

  // 响应策略
  on EDGE_DETECTED_LEFT  → 紧急停止 → 后退 50mm → 右转 45° → 继续
  on EDGE_DETECTED_RIGHT → 紧急停止 → 后退 50mm → 左转 45° → 继续
  on BOTH_EDGES          → 紧急停止 → 后退 80mm → 180° 调头

  同时:
    - 播放 "哇好危险!" 语音
    - 表情切换 SURPRISED
    - WebUI 推送事件 {"type":"event","event":"edge_detected","side":"left"}
```

### 3.4 功耗与延迟

- 单 TOF 功耗: 20mW (active), 1μW (standby)
- 测量时间: 典型 20ms (50Hz 足够)
- 防跌落响应延迟: < 60ms (传感器读取 + 决策 + 刹车)

---

## 四、电容触摸交互

### 4.1 硬件方案

**方案选择: ESP32-S3 内置触摸传感器**

ESP32-S3 有 14 个电容触摸引脚 (TOUCH0~TOUCH13)，灵敏度可通过寄存器调节，无需外部芯片。

```
头部触摸实现:
  - TOUCH4 (GPIO4, 与 I2C SDA 共用 — 需分时或另选 TOUCH 脚)
  - 更优方案: 使用 TOUCH13 (GPIO14, 与 ADC_BAT 分时)
  - 触摸电极: 贴在头壳内壁的铜箔胶带 (10×10mm)，通过导电布连接到 GPIO
```

> GPIO14 同时是 ADC_BAT，但电池检测 1Hz 低频采样，触摸检测用中断驱动，分时使用不冲突。

### 4.2 触摸检测算法

```cpp
// ESP32-S3 内置 Touch 配置
#define TOUCH_PIN     TOUCH13  // GPIO14
#define TOUCH_THRESHOLD  8000  // 需要实机校准
#define TOUCH_FILTER_MS  7     // 去抖动

// 触摸检测
void TouchSensor::init() {
    // 读取未触摸基准值
    touch_pad_init();
    touch_pad_set_voltage(TOUCH_HVOLT_2V7, TOUCH_LVOLT_0V5, TOUCH_HVOLT_ATTEN_1V);
    touch_pad_config(TOUCH_PIN);
    baseline = 0;
    for (int i = 0; i < 10; i++) {
        uint32_t val;
        touch_pad_read_raw_data(TOUCH_PIN, &val);
        baseline += val;
    }
    baseline /= 10;
}

bool TouchSensor::isTouched() {
    uint32_t val;
    touch_pad_read_raw_data(TOUCH_PIN, &val);
    // 触摸时电容增大，读数下降
    return (baseline - val) > TOUCH_THRESHOLD;
}
```

### 4.3 交互逻辑

```
触摸类型        检测方式                     响应行为
────────────────────────────────────────────────────────
单击 (< 300ms)  触摸→释放 间隔 <300ms       随机表情 + "啾~" 音效
双击 (< 600ms)  连续两次单击                 跳舞动画 + 爱心眼
长按 (> 1.5s)   持续触摸                     进入 "按摩模式": 闭眼 + 身体微摆
连续抚摸        多次快速触摸 (>2次/秒)        兴奋发抖 + "好舒服~"

睡眠唤醒:
  待机 > 5 分钟后 → 进入低功耗模式 (关闭舵机, 降低遥测推送)
  触摸唤醒 → 睁眼 + "早上好~" + 恢复平衡
```

### 4.4 与非触摸 GPIO 协作

头部触摸同时保留按键唤醒 (BOOT 键)，二选一触发即可:
- BOOT 键 → AI 对话
- 头部触摸 → 互动反馈 (不触发对话)

---

## 五、离线语音唤醒

### 5.1 ESP-SR 框架

Espressif 官方 ESP-SR (Speech Recognition) 库支持 ESP32-S3 本地离线唤醒词识别：

```
特性:
  - 基于 MultiNet 声学模型, 运行于 ESP32-S3 的 NN 加速器
  - 支持自定义唤醒词 (中/英文, 最多 3 个)
  - 内存占用: ~2MB Flash (模型) + ~500KB PSRAM (运行时)
  - 推理时间: ~50ms (单次)
  - 功耗增加: ~50mW (持续监听)
```

### 5.2 集成方案

```
ESP-IDF 组件添加:
  esp-sr (v1.5+)
  esp-nn (神经网络加速)

Arduino 层封装:
  src/audio/wake_engine.cpp/h  ← 新增模块

唤醒词: "嘿企鹅" (Hey Penguin)
         可选备选: "小企鹅" / "PenguinBot"
```

### 5.3 唤醒流水线

```
常态: INMP441 持续录音 @ 16kHz 16bit → 环形缓冲区 (3s)
         │
         ▼
  ESP-SR MultiNet 持续推理 (~50ms/帧)
         │
    ┌────▼────┐
    │ 命中唤醒词│ → 置信度 ≥ 0.65 (可调)
    └────┬────┘
         │
         ▼
  ┌──────────────┐
  │ 唤醒确认      │ → NeoPixel 亮蓝色
  │ 提示音 + 眼亮 │ → "叮咚" 提示音 (预存 PCM)
  └──────┬───────┘
         │
         ▼
  ┌──────────────┐
  │ 对话模式      │ → 以下 5 秒内的语音送入云端 STT
  │ (类似按键触发) │ → 5 秒无语音则回到监听状态
  └──────────────┘
```

### 5.4 性能预期

| 指标 | 值 |
|------|-----|
| 唤醒词命中率 | ≥ 90% (安静环境) |
| 误唤醒率 | ≤ 1 次/小时 |
| 唤醒延迟 | < 300ms |
| 持续功耗 | +50mW |

> ESP-SR 资源占用较多 (2MB Flash + 500KB PSRAM)。若 Flash 紧张，可保持按键触发为主，唤醒词作为可选编译宏 `#define ENABLE_WAKE_WORD`。

---

## 六、自动充电坞

### 6.1 硬件设计

```
充电坞 (Dock):
  ┌──────────────────────────────┐
  │  IR LED Beacon (38kHz 调制)   │ ← 引导信号
  │  [充电触点+]  [充电触点-]     │ ← 弹簧针 (Pogo Pin)
  │  5V/2A USB-C 供电            │
  │  充电状态 LED (红=充电中/绿=满)│
  └──────────────────────────────┘

充电接收端 (Robot 底部):
  - 2 个圆形导电触盘 (Φ6mm 镀镍铜片) 嵌入底盖
  - 1 个 VS1838B IR 接收器 (指向下方，38kHz 解调)
  - 内部二极管防反接 + 肖特基防逆流
```

### 6.2 引导与对接算法

```
低电量自动回充流程:

1. 触发条件: 电池 < 15% 且空闲 > 10s

2. IR 信标搜索 (旋转扫描):
   robot.turnInPlace(30°/s)   // 原地慢速旋转
   while (ir_receiver.noSignal()):
       rotate

3. 发现信标:
   ir_angle = 接收信号最强的方向
   robot.turnToAngle(ir_angle)

4. 直线接近:
   // IR 信号强度 ∝ 1/距离² → 用于粗略距离估计
   while (ir_strength < DOCK_STRENGTH):
       robot.moveForward(40)   // 低速前进
       courseCorrect(ir_signal_left, ir_signal_right)

5. 接触确认:
   // 充电电压检测 (ADC 检测触点电压)
   if (adc_dock > 3.0V):
       motor.stop()
       enable_charging()       // 断开电池→电机，接通触点→充电
       display.show("⚡ 充电中")
       play_sound("charge_start.pcm")

6. 充电完成:
   if (battery >= 95%):
       disable_charging()
       robot.moveBackward(30)  // 脱离触点
       display.show("😊 充满啦")
```

### 6.3 充电坞 ID 与多机器人支持

充电坞 IR 信标发送 8-bit 编码 (每 100ms 发送一组脉冲，编码 Dock ID):

```
IR 协议 (38kHz NEC):
  地址码: 0x50 (PenguinBot 充电坞)
  数据码: Dock ID (0x01~0x08, 最多 8 个子机)
  间隔: 100ms
```

多机器人场景下各识别自己的 Dock。不匹配的 Dock 信号将被忽略。

### 6.4 安全保护

- 触点仅在检测到正确 IR 编码后使能充电（防止异物导致短路）
- 触点使能前确认电池极性正确
- 触点充电电流限制 1A (通过 TP5100 输入限流)
- 充电过程每 5s 检测触点温度 (NTC 热敏电阻或通过 ADC 估算)
- 异常过热 (> 55°C) → 断开充电 → 倒退离坞

### 6.5 充电坞外壳

3D 打印件，底座 + 挡板结构:
- 底座: 斜面引导槽 (引导机器人轮子对正)
- 挡板: 限制机器人前进位置，确保触点精确接触
- 材质: PETG 黑色
- 打印时间: ~3h

---

## 七、高精度 IMU 升级

### 7.1 选型对比

| 参数 | MPU6050 (V2) | ICM-42688-P (V3) | 提升 |
|------|-------------|------------------|------|
| 陀螺零偏稳定性 | ~5°/hr | 0.1°/hr | **50×** |
| 陀螺噪声密度 | 0.01°/s/√Hz | 0.0028°/s/√Hz | **3.5×** |
| 加速度计噪声 | 400μg/√Hz | 70μg/√Hz | **5.7×** |
| 接口 | I2C (400kHz) | SPI (24MHz) | **60×** |
| 输出数据率 | 最高 1kHz | 最高 32kHz | **32×** |
| FIFO | 1KB | 2.25KB | 2.25× |
| 温度漂移补偿 | 无 | 内置 | — |
| 封装 | QFN-24 | LGA-14 (2.5×3mm) | 体积-40% |
| 价格 | ¥5 | ¥18 | — |

### 7.2 硬件连接

```
ICM-42688-P 接 ESP32-S3 SPI3:

  CS    → GPIO38
  SCLK  → GPIO35  (SPI3 CLK, 最高 24MHz)
  MOSI  → GPIO36  (SPI3 MOSI)
  MISO  → GPIO37  (SPI3 MISO)
  INT   → GPIO39  (中断, 数据就绪)
  VDDIO → 3.3V
  VDD   → 3.3V
  GND   → GND
```

### 7.3 固件改动

```cpp
// src/balance/imu_manager.cpp (V3 版)

class IMUManager {
    // 使用 ICM-42688-P 内置 DLPF + 低噪声模式
    void begin() {
        // SPI 24MHz 初始化
        // 配置: Gyro ±250dps, Accel ±4g, ODR 1kHz
        // 启用: 温度补偿, 抗混叠滤波
        // FIFO 模式: 批量读取减少 SPI 开销
    }

    // 互补滤波系数调整
    // α 从 0.96 → 0.99 (陀螺仪零漂更好, 可更信任)
    // 1-α = 0.01 (加速度计只需极缓慢修正)
    float alpha = 0.99;

    // 温度补偿:
    // ICM-42688-P 内置温度传感器 → 运行时自动补偿
    // 无需手动校准 (或仅上电时 1s 快速校准)
};
```

### 7.4 平衡性能提升

| 指标 | V2 (MPU6050) | V3 (ICM-42688-P) | 提升 |
|------|-------------|------------------|------|
| 静态角度漂移 | < 0.5°/min | < 0.05°/min | **10×** |
| 角度估计噪声 | ~0.1° RMS | ~0.02° RMS | **5×** |
| 扰动恢复时间 | < 1.0s | < 0.3s | **3×** |
| 稳态站立误差 | < ±1.5° | < ±0.3° | **5×** |
| 温度适应性 | 需重新校准 | 自动补偿 | — |

> ICM-42688-P 的提升使得 PID 参数可设得更激进，站立更稳，移速更快。

---

## 八、视觉模块

### 8.1 硬件

- **摄像头**: OV2640 200W 像素 (1600×1200 max)
- **接口**: 8-bit Parallel + I2C SCCB (兼容 ESP32-S3 Camera Slave)
- **镜头**: 68° FOV, 焦距可调 (M6 螺纹)
- **安装位置**: 头部前壳，TFT 屏幕上方 (双目之间)
- **连接**: FPC 排线 (12P 0.5mm 间距) 从头部穿入机身 PCB

### 8.2 引脚分时复用

OV2640 使用 8-bit 并口，需要 11 个 GPIO。ESP32-S3 引脚紧张，采用 **分时复用** 策略:

```
摄像头仅在以下情况激活:
  1. 用户请求拍照 (WebUI 或 App)
  2. 充电坞搜索模式 (辅助 IR 引导)
  3. 可选: 人脸检测触发互动

激活时:
  - 电机停止 (平衡保持)
  - TOF 停止 (不是同时需要)
  - SPI3 IMU 继续 (平衡仍需 IMU)

引脚复用表:
  D0=GPIO14 (与 ADC_BAT 分时 — 拍照时暂停电池检测)
  D1=GPIO21
  D2=GPIO47 (与 TOF_INT 分时)
  D3=GPIO48 (与 TOF_INT / NeoPixel 分时)
  D4=GPIO45 (与 PWMB 分时 — 拍照时电机停转)
  D5=GPIO38 (与 IMU_CS 分时 — 暂切换 CS 为 GPIO)
  D6=GPIO39 (与 IMU_INT 分时)
  D7=GPIO40 (与 AIN1 分时 — 拍照时电机停转)
```

> **简化方案**: 若分时太复杂，可先跳过并口摄像。考虑 ESP32-S3-EYE 子板方案 (带独立 Camera FPC 座)，或降级为定时拍照 (减少实时性要求)。

### 8.3 功能模块

```
src/vision/
  ├── camera_driver.cpp/h     # OV2640 驱动 (基于 ESP32-CAM 框架)
  ├── image_proc.cpp/h        # JPEG 编码 + 简易图像处理
  └── vision_task.cpp/h       # 视觉任务 (低频, 优先级 4)

功能列表:
  Phase 1 (必达):
    - 拍照上传: WebUI/App 一键拍照 → JPEG → WebSocket 传输
    - 充电坞定位辅助: 检测 IR LED 光斑位置

  Phase 2 (进阶):
    - 人脸检测: 触发打招呼动画 ("发现人类!")
    - 颜色追踪: 跟踪特定颜色球体 (桌面互动)

  Phase 3 (远程):
    - 视频流: MJPEG 流推送至 WebUI (5fps @ 320×240)
    - 简易 SLAM: 桌面边界建图
```

### 8.4 拍照流程

```
WebUI 点击拍照 → {"cmd":"camera_capture","params":{"format":"jpeg","res":"800x600"}}
  → CameraTask: init OV2640 (100ms)
  → Capture frame (33ms)
  → JPEG encode (ESP32-S3 HW encoder, ~50ms)
  → Base64 encode + chunked WebSocket 分片发送 (~200ms @ 50KB JPEG)
  → WebUI 实时显示
```

---

## 九、手机 App

### 9.1 技术选型

```
方案:          React Native 0.76+ (跨平台 iOS + Android)
状态管理:      Zustand (轻量)
BLE 库:        react-native-ble-plx
图表:          victory-native (遥测曲线)
语言:          TypeScript
构建:          Expo SDK 52+
```

> 选择 React Native 而非 Flutter 的原因: JS 生态更丰富，BLE 库更成熟，团队招聘更容易。

### 9.2 功能设计

```
App 信息架构:

├── 首页 (仪表盘)
│   ├── 实时 3D 姿态可视化 (Lottie/Canvas)
│   ├── 遥测卡片 (俯仰角/速度/电量/信号)
│   └── 快捷表情按钮 (7 个常用)
│
├── 控制 (虚拟摇杆)
│   ├── 全向摇杆 + 速度调节
│   ├── 动作预设库 (挥手/跳舞/蹲下...)
│   └── 键盘模式 (横屏)
│
├── AI 对话
│   ├── 聊天界面 (文字对话)
│   ├── 语音按钮 (手机端录音 → 直连 AI API)
│   └── 对话历史
│
├── 设置
│   ├── PID 参数调节 + 示波器
│   ├── 舵机标定 + 动画编辑
│   ├── AI 配置 (API Key + 提示词)
│   ├── WiFi 管理 (STA 网络切换)
│   └── 固件 OTA (通过手机下载 + BLE 传输)
│
└── 发现页
    ├── 周边 PenguinBot 扫描 (BLE)
    ├── 充电坞配对
    └── 社区按钮 (预留)
```

### 9.3 BLE GATT 服务设计

```
Service UUID: 4fafc201-1fb5-459e-8fcc-c5c9c331914b

Characteristics:

  // 遥测数据流 (Notify, 20Hz)
  TELEMETRY_CHAR   (UUID: beb5483e-36e1-4688-b7f5-ea07361b26a8)
    - Notify only
    - Payload: JSON 压缩 (MessagePack 节省 BLE 带宽)
    - 20Hz → 每包 ~40 bytes

  // 命令通道 (Write)
  COMMAND_CHAR     (UUID: beb5483e-36e1-4688-b7f5-ea07361b26a9)
    - Write without response
    - Payload: JSON {"cmd":"move","params":{...}}
    - MTU: 185 bytes (足够大部分命令)

  // 事件通道 (Notify)
  EVENT_CHAR       (UUID: beb5483e-36e1-4688-b7f5-ea07361b26aa)
    - Notify
    - Payload: JSON 事件消息 (报警/状态变更)

  // OTA 通道 (Write + Notify, 混合模式)
  OTA_CHAR         (UUID: beb5483e-36e1-4688-b7f5-ea07361b26ab)
    - 分片传输, 每包 512 bytes
    - CRC 校验 + 重传机制
```

### 9.4 连接逻辑

```
App 启动:
  → 扫描 BLE 广播 (PenguinBot 发射: name="PenguinBot-XXXX")
  → 用户点击连接 → BLE 配对 + 获取 BLE MAC
  → 通过 BLE 获取当前 WiFi 信息 (SSID + IP)
  → 可选 WiFi 直连模式 (切换 WebSocket 通信, 更高带宽)
  
优先级: WiFi (WebUI 全功能) > BLE (手机 App 核心控制) > 两者并行
```

---

## 十、机械结构变更

### 10.1 变更总览

| 变更项 | 原因 | 影响零件 |
|--------|------|---------|
| 定制 PCB 替代多模块 | 体积减少 | 机身左右壳内部安装柱全部重设计 |
| TOF ×2 安装 | 新增传感器 | 底盖新增 TOF 窗口 + 安装位 |
| 充电触点 | 新增功能 | 底盖嵌入 2 个金属触盘 |
| 触摸电极 | 新增功能 | 头壳前盖内壁贴铜箔 |
| 摄像头开孔 | 新增功能 | 头壳前盖新增 Φ6mm 摄像头孔 |
| IMU 焊盘变小 | 模块升级 | PCB 安装位调整 (IMU 不再独立模块) |
| 整体缩小 | 单板 PCB 节省空间 | BODY_W 从 60→48mm, BODY_D 55→42mm |

### 10.2 更新后的核心尺寸

```openscad
// mechanical/config.scad V3.0 更新值

// PCB 尺寸 (定制单板)
PCB_W = 56.0;
PCB_D = 38.0;
PCB_T = 1.6;

// 机身尺寸调整 (PCB 缩小带来的空间节省)
BODY_W = 48.0;      // V2: 60.0 (-20%)
BODY_D = 42.0;      // V2: 45.0 (-7%)
BODY_H = 48.0;      // V2: 55.0 (-13%)
HEAD_DIAMETER = 55.0; // 保持不变 (视觉比例)
ROBOT_TOTAL_H = 142.0; // V2: 155.0 (-8%)

// 新增: 充电触点坐标
DOCK_CONTACT_SPACING = 18.0;   // 两个触点间距
DOCK_CONTACT_D = 6.0;          // 触盘直径
DOCK_CONTACT_Z = -2.0;         // 触盘凸出底盖 2mm

// 新增: TOF 安装
TOF_WINDOW_W = 6.0;   // TOF 发射/接收窗
TOF_WINDOW_H = 3.0;
TOF_TILT_ANGLE = 45;  // 下倾角度
TOF_SPACING = 28.0;   // 两个 TOF 间距

// 新增: 摄像头
CAM_HOLE_D = 6.5;     // 摄像头镜头孔 (M6 螺纹镜筒)
CAM_HOLE_Z = 12.0;    // 距头部顶部距离
```

### 10.3 更新后的 OpenSCAD 文件

| 文件 | 变更内容 |
|------|---------|
| `config.scad` | 新增 TOF/CAM/TOUCH/DOCK 参数，调整 BODY 尺寸 |
| `body.scad` | PCB 安装柱位置重设计 (4 柱 → 螺丝位)，TOF 安装座，充电触点通孔 |
| `head.scad` | 摄像头开孔，触摸电极安装槽 |
| `leg.scad` | 不变 (舵机和电机几何不变) |
| `wheel.scad` | 不变 |
| `dock.scad` | **新文件**: 充电坞底座 + 挡板 + IR 窗 + 触点安装位 |

---

## 十一、软件架构升级

### 11.1 文件增量

```
firmware/src/  (V3.0 新增):

├── vision/                      ← 新增模块
│   ├── camera_driver.cpp/h     # OV2640 驱动
│   └── vision_task.cpp/h       # 视觉任务 (5Hz)

├── audio/
│   ├── wake_engine.cpp/h       ← 新增: ESP-SR 离线唤醒词

├── sensors/
│   ├── tof_sensor.cpp/h        ← 新增: VL53L4CD ×2 级联驱动
│   ├── touch_sensor.cpp/h      ← 新增: ESP32-S3 电容触摸
│   └── ir_receiver.cpp/h       ← 新增: 红外编码接收

├── charging/
│   └── dock_manager.cpp/h      ← 新增: 充电坞引导与控制

├── comm/
│   ├── ble_server.cpp/h        ← 新增: BLE GATT 服务
│   └── protocol.cpp/h          ← 更新: 新增命令处理
```

### 11.2 更新的 FreeRTOS 任务表

| 任务名 | 优先级 | 周期 | 核心 | 栈 | V3 职责变化 |
|--------|--------|------|------|-----|-----------|
| `balance` | 25 | 200Hz | Core 1 | 4096 | + TOF 防跌落紧急处理 |
| `conversation` | 12 | 50Hz | Core 0 | 8192 | + 离线唤醒词触发 |
| `servo` | 10 | 50Hz | Core 0 | 3072 | 不变 |
| `display` | 8 | 30Hz | Core 0 | 8192 | + 摄像头预览叠加 |
| `comm` | 5 | 20Hz | Core 0 | 8192 | + BLE 遥测广播 |
| `dock` | 6 | 10Hz | Core 0 | 4096 | **新增**: 充电引导与保护 |
| `vision` | 4 | 5Hz | Core 0 | 16384 | **新增**: 拍照/视频帧处理 |
| `monitor` | 1 | 1Hz | Core 0 | 2048 | + 充电状态检测 |

### 11.3 更新的启动流程

```
上电
├─ GPIO / NVS / 日志初始化
├─ I2C0 初始化 → I2C Scan: PCA9685(0x40)
├─ SPI2 初始化 → ST7789 启动画面 "PenguinBot V3"
├─ SPI3 初始化 → ICM-42688-P 自检 + 温度补偿
├─ I2S0 全双工初始化 → INMP441 + MAX98357
├─ TB6612 / AS5600 GPIO 初始化
├─ TOF ×2 I2C 级联初始化 (0x52 → 0x54/0x55)
├─ OV2640 初始化 (低功耗待机)
├─ Touch 传感器初始化 + 基准采样
├─ IR 接收器 GPIO 初始化
├─ ICM-42688-P 校准 (静止 1s, 内置自动校准)
├─ ESP-SR 唤醒词引擎加载 (异步, ~800ms)
├─ WiFi AP 启动 + BLE 广播启动
├─ WebSocket 服务器 + BLE GATT 注册
├─ SPIFFS 挂载 → HTTP/WS 路由
├─ AI 服务初始化
├─ 创建 FreeRTOS 任务 (8 个)
├─ 启动看门狗 (3s 超时)
└─ 切换到 STAND 平衡模式
```

### 11.4 新增 WebSocket 命令 (V3)

```json
// 摄像头
{"cmd":"camera_capture","params":{"format":"jpeg","res":"800x600"}}
{"cmd":"camera_stream","params":{"action":"start","fps":5}}

// 触摸
{"cmd":"touch_config","params":{"sensitivity":0.8}}

// 充电
{"cmd":"dock_go","params":{}}
{"cmd":"dock_cancel","params":{}}

// 离线唤醒词
{"cmd":"wake_config","params":{"enable":true,"threshold":0.6}}

// TOF
{"cmd":"tof_calibrate","params":{}}

// BLE
{"cmd":"ble_config","params":{"name":"MyPenguin","tx_power":4}}
```

### 11.5 更新后 config.h 新增宏

```cpp
// ===== V3.0 新增配置 =====

// TOF 激光测距
#define TOF_DESK_DISTANCE    80    // 桌面预设距离 mm
#define TOF_EDGE_THRESHOLD   130   // 超此距离判为边缘

// 电容触摸
#define TOUCH_PIN            TOUCH13   // GPIO14
#define TOUCH_THRESHOLD      8000      // 需实机校准
#define TOUCH_FILTER_MS      7

// 离线唤醒词
#define WAKE_WORD_ENABLE     1
#define WAKE_WORD_THRESHOLD  0.65f
#define WAKE_LISTEN_TIMEOUT  5000   // 唤醒后等待指令 ms

// 充电坞
#define DOCK_IR_FREQ         38000   // 38kHz 载波
#define DOCK_BAT_LOW_PCT     15      // 低电量触发回充
#define DOCK_APPROACH_SPEED  40      // 对接速度
#define DOCK_ALIGN_TIMEOUT   30000   // 30s 找不到则放弃

// 摄像头
#define CAM_ENABLE           1
#define CAM_JPEG_QUALITY     12      // 0-63, 越小质量越高
#define CAM_DEFAULT_RES      CAMERA_GRAB_800x600

// BLE
#define BLE_DEVICE_NAME      "PenguinBot-"
#define BLE_TX_POWER         4       // 0-7, 发射功率
#define BLE_MTU              185

// ICM-42688-P
#define IMU_SPI_HOST         SPI3_HOST
#define IMU_SPI_FREQ         24000000  // 24MHz
#define IMU_GYRO_FS          GYRO_CONFIG0_FS_SEL_250dps
#define IMU_ACCEL_FS         ACCEL_CONFIG0_FS_SEL_4g
#define IMU_ODR              1000      // 1kHz output rate

// 视觉任务
#define PRIO_VISION          4
#define PRIO_DOCK            6
```

---

## 十二、完整 BOM (V3.0)

### 12.1 电子元器件

| 序号 | 物料 | 型号/规格 | 数量 | 单价 | 金额 |
|------|------|----------|------|------|------|
| 1 | 主控模块 | ESP32-S3-WROOM-1 N16R8 | 1 | ¥28 | ¥28 |
| 2 | **定制 PCB** | 56×38mm 4L FR-4 ENIG | 1 | ¥15 | ¥15 |
| 3 | **PCB SMT 贴片** | 嘉立创/捷配 经济型 | 1 | ¥30 | ¥30 |
| 4 | **IMU (升级)** | **ICM-42688-P** LGA-14 | 1 | **¥18** | **¥18** |
| 5 | 轮毂电机 | N20 6V 200RPM 金属齿轮 | 2 | ¥25 | ¥50 |
| 6 | 磁编码器 | AS5600 模块 | 2 | ¥8 | ¥16 |
| 7 | 电机驱动 | TB6612FNG 芯片 (SSOP-24) | 1 | ¥4 | ¥4 |
| 8 | 舵机 | MG90S 金属齿轮 14g | 5 | ¥8 | ¥40 |
| 9 | 舵机驱动 | PCA9685 芯片 (TSSOP-28) | 1 | ¥3.5 | ¥3.5 |
| 10 | 显示屏 | 2.0" IPS TFT ST7789 240×320 | 1 | ¥18 | ¥18 |
| 11 | 电池 | 2S LiPo 7.4V 1500mAh 35C | 1 | ¥45 | ¥45 |
| 12 | 充电 IC | TP5100 模块 (充电安全关键件) | 1 | ¥12 | ¥12 |
| 13 | 降压 IC | **SY8089AAAC** SOT-23-5 | 2 | ¥1.5 | ¥3 |
| 14 | 音频功放 | MAX98357 模块 | 1 | ¥8 | ¥8 |
| 15 | 微型喇叭 | 20×30mm 3W 4Ω | 1 | ¥5 | ¥5 |
| 16 | I2S 麦克风 | INMP441 模块 | 1 | ¥8 | ¥8 |
| 17 | **TOF 传感器** | **VL53L4CD** 模块 ×2 | 2 | **¥12** | **¥24** |
| 18 | **摄像头** | **OV2640** 模块 + FPC | 1 | **¥15** | **¥15** |
| 19 | **触摸感应膜** | 铜箔 + 导电布 | 1 | **¥3** | **¥3** |
| 20 | **充电触点** | Pogo Pin 弹簧针 + 镀镍触盘 | 1 套 | **¥8** | **¥8** |
| 21 | **IR 模块** | IR LED (5mm) + VS1838B 接收 | 1 对 | **¥6** | **¥6** |
| 22 | 磁铁 | Φ6×2mm N35 径向 | 2 | ¥1 | ¥2 |
| 23 | 电源开关 | SK12D07 拨动开关 | 1 | ¥1 | ¥1 |
| 24 | JST 接插件 | JST-PH/JST-XH/排针排母 | 若干 | — | ¥10 |
| 25 | 硅胶线+热缩管+焊锡 | — | 1 套 | — | ¥10 |
| 26 | USB-C 母座 | 6P 贴片 | 2 | ¥1 | ¥2 |

**电子元器件小计: ¥384.50**

### 12.2 紧固件

| 序号 | 物料 | 规格 | 数量 | 金额 |
|------|------|------|------|------|
| 27 | M2×6 自攻螺丝 | 304 不锈钢 | 20 | ¥2 |
| 28 | M2×10 自攻螺丝 | 304 不锈钢 | 8 | ¥1 |
| 29 | M2×12 铜柱 | 黄铜镀镍 | 4 | ¥2 |
| 30 | M2 螺母+垫片 | 304 不锈钢 | 8 | ¥1 |
| 31 | M2×8 圆头螺丝 | 304 不锈钢 | 8 | ¥1 |
| 32 | 3M 双面胶垫 | 10×10mm | 8 | ¥2 |

**紧固件小计: ¥9**

### 12.3 耗材

| 序号 | 物料 | 规格 | 数量 | 金额 |
|------|------|------|------|------|
| 33 | PLA+ 白色 | eSUN 1kg | 1 | ¥65 |
| 34 | PETG 黑色 | eSUN 1kg | 1 | ¥65 |
| 35 | TPU 95A 黑色 | eSUN 1kg | 1 | ¥65 |

**耗材小计: ¥195** (可打印 4~6 套机体, 新增充电坞)

### 12.4 总计

| 类别 | V2 金额 | V3 金额 | 变化 |
|------|---------|---------|------|
| 电子元器件 | ¥286.5 | ¥384.5 | +¥98 |
| 紧固件 | ¥10 | ¥9 | -¥1 |
| 耗材 | ¥195 | ¥195 | ¥0 |
| **合计** | **¥491** | **~¥589** | +¥98 |

> V3.0 虽然功能大幅增加，但成本仅增加 ~¥98 (20%)。若考虑到 PCB 集成的可靠性提升和故障率下降，长期综合成本更低。

---

## 十三、V2 → V3 迁移指南

### 13.1 硬件迁移 (已有 V2 实机的用户)

**方式 A: 渐进式升级 (推荐)**

```
Phase A1: 传感器升级 (¥50)
  ├── 替换 IMU: MPU6050 → ICM-42688-P (需飞线到 SPI)
  ├── 新增 TOF ×2 (飞线到 I2C + GPIO)
  └── 固件更新 → 体验防跌落 + 更高稳定性

Phase A2: 互动体验 (¥18)
  ├── 新增触摸感应 (铜箔贴头壳内)
  ├── 新增摄像头模块
  └── 固件更新 → 摸头杀 + 拍照

Phase A3: 充电坞 (¥20)
  ├── 打印充电坞外壳
  ├── 安装触点 + IR 模块
  └── 固件更新 → 自动回充

Phase A4: PCB 替换 (¥45)
  ├── 购买 V3 定制 PCB
  ├── 移植现有 ESP32-S3 模块
  └── 完整 V3 体验
```

**方式 B: 全量替换**

直接制作完整 V3 新机 (¥589)，V2 保留为备机。

### 13.2 固件迁移

```bash
# PlatformIO 依赖更新
lib_deps =
    # 现有依赖保持不变
    adafruit/Adafruit MPU6050 @ ^2.2
    adafruit/Adafruit PWM Servo Driver Library @ ^2.1
    bodmer/TFT_eSPI @ ^2.5
    bblanchon/ArduinoJson @ ^7.0
    me-no-dev/AsyncTCP @ ^3.1
    me-no-dev/ESPAsyncWebServer @ ^3.0
    # V3 新增
    stm32duino/VL53L4CD @ ^1.0        # TOF
    espressif/esp-sr @ ^1.5           # 离线唤醒词
    h2zero/NimBLE-Arduino @ ^1.4      # BLE (替换 Bluedroid)

# build_flags 新增:
build_flags =
    -D PENGUINBOT_V3=1
    -D ENABLE_TOF
    -D ENABLE_TOUCH
    -D ENABLE_WAKE_WORD
    -D ENABLE_CAMERA
    -D ENABLE_DOCK
    -D ENABLE_BLE
    -D ICM42688_IMU
```

### 13.3 兼容性说明

| 组件 | V2 → V3 兼容 |
|------|-------------|
| ESP32-S3 模块 | ✓ 可拆下焊到 V3 PCB |
| MG90S 舵机 ×5 | ✓ 完全复用 |
| N20 电机 ×2 | ✓ 完全复用 |
| AS5600 编码器 ×2 | ✓ 完全复用 |
| ST7789 显示屏 | ✓ 完全复用 |
| INMP441 / MAX98357 | ✓ 完全复用 |
| 2S LiPo 电池 | ✓ 完全复用 |
| 3D 打印外壳 | ✗ 尺寸变更，需重新打印 |

---

## 附录 A：新增模块文件清单

| 模块 | 文件 | 功能 |
|------|------|------|
| TOF 驱动 | `src/sensors/tof_sensor.cpp/h` | VL53L4CD ×2 级联, I2C 地址切换, 距离开销补偿 |
| 触摸驱动 | `src/sensors/touch_sensor.cpp/h` | ESP32-S3 Touch 传感器, 手势识别 (单击/双击/长按) |
| IR 接收 | `src/sensors/ir_receiver.cpp/h` | VS1838B 38kHz 解调, NEC 协议解码, 充电 Dock ID 校验 |
| 唤醒引擎 | `src/audio/wake_engine.cpp/h` | ESP-SR MultiNet 封装, 唤醒词管理, 置信度阈值 |
| 充电管理 | `src/charging/dock_manager.cpp/h` | 回充状态机, 信标搜索, 对接控制, 充电保护 |
| 摄像头 | `src/vision/camera_driver.cpp/h` | OV2640 初始化, JPEG 采样, Base64 编码 |
| 视觉任务 | `src/vision/vision_task.cpp/h` | 5Hz 视觉处理, 拍照, 充电定位辅助 |
| BLE 服务 | `src/comm/ble_server.cpp/h` | GATT 服务注册, 遥测 Notify, 命令 Write, OTA 通道 |
| PCB 设计 | `pcb/penguinbot_v3.kicad_pro` | KiCad 8 工程文件 |
| PCB 原理图 | `pcb/penguinbot_v3.sch` | 完整原理图 (ESP32-S3 + TB6612 + PCA9685 + SY8089 + ICM-42688) |
| PCB 布局 | `pcb/penguinbot_v3.kicad_pcb` | 4 层板 Layout |
| BOM | `pcb/penguinbot_v3_bom.csv` | PCB 焊接 BOM (贴片元件) |
| 充电坞 | `mechanical/dock.scad` | 充电坞底座 + 引导槽 + 触点安装位 |
| App 工程 | `app/` | React Native + TypeScript 手机 App |

## 附录 B：V3.0 关键设计决策记录

| 决策 | 选项 A | 选项 B | 选择 | 原因 |
|------|--------|--------|------|------|
| IMU 接口 | I2C (兼容 V2) | SPI (新引脚) | **SPI** | ICM-42688-P 推荐 SPI 模式, 速度更快 |
| TOF 型号 | VL53L0X | **VL53L4CD** | VL53L4CD | 视场角更窄, 更适合边缘检测 |
| 触摸方案 | 外部 TTP223 | **ESP32-S3 内置 Touch** | 内置 | 零成本, 省 1 个模块 |
| BLE 库 | Bluedroid | **NimBLE** | NimBLE | 内存占用少 50%, 更稳定 |
| 摄像头 | OV2640 | GC032A | OV2640 | ESP32-CAM 生态成熟, 大量参考代码 |
| 充电充电 IC | 集成到 PCB | 保留 TP5100 模块 | **保留模块** | 充电安全关键, 成熟方案不轻易改 |
| App 框架 | Flutter | **React Native** | React Native | BLE 库成熟, JS 生态丰富 |
| PCB 层数 | 2 层 | **4 层** | 4 层 | 完整 GND 平面对抗 EMI, 信号完整性保障 |

---

> **项目仓库**: `PenguinBot/`
> **设计日期**: 2026-05-15
> **版本**: V3.0 (基于 V2.0 迭代)
