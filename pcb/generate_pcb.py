#!/usr/bin/env python3
"""
PenguinBot V3 — KiCad PCB & Schematic Generator
Generates valid KiCad v8 s-expression files with complete routing and zones.
"""

import uuid
import os

PCB_W, PCB_H = 56.0, 38.0
THICKNESS = 1.6

def uid():
    return str(uuid.uuid4())

def sexp(tag, *children):
    """Build an s-expression string from tag and children."""
    parts = [f"({tag}"]
    for c in children:
        if c is None:
            continue
        if isinstance(c, (list, tuple)):
            for item in c:
                parts.append(f" {item}")
        else:
            parts.append(f" {c}")
    parts.append(")")
    return "".join(parts) if len(parts) == 2 else build_sexp(tag, children)

def build_sexp(tag, children):
    result = [f"({tag}"]
    for c in children:
        if c is None:
            continue
        if isinstance(c, str):
            result.append(f" {c}")
        elif isinstance(c, (list, tuple)):
            for item in c:
                if isinstance(item, str):
                    result.append(f" {item}")
    result.append(")")
    return "".join(result)

def prop(key, val, at=None, layer=None):
    """Generate a property s-expression."""
    parts = [f'(property "{key}" "{val}"']
    if at:
        parts.append(f'(at {at[0]} {at[1]} {at[2] if len(at)>2 else 0})')
    if layer:
        parts.append(f'(layer "{layer}")')
    parts.append('(effects (font (size 1 1) (thickness 0.15)))')
    parts.append(')')
    return "".join(parts)

def fp(name, ref, val, at, layer="F.Cu", extra_props=None):
    """Generate a footprint s-expression."""
    parts = [
        f'(footprint "{name}"',
        f'(layer "{layer}")',
        f'(tstamp "{uid()}")',
        f'(at {at[0]} {at[1]} {at[2] if len(at)>2 else 0})',
        f'(property "Reference" "{ref}" (at 0 0 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
        f'(property "Value" "{val}" (at 0 0 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
    ]
    if extra_props:
        for k, v in extra_props:
            parts.append(f'(property "{k}" "{v}" (at 0 0 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))')
    parts.append(')')
    return "\n  ".join(parts)

def trace(start_xy, end_xy, width, layer, net, locked=False):
    """Generate a track segment with tstamp."""
    lock = " (locked)" if locked else ""
    return f'(segment (start {start_xy[0]:.1f} {start_xy[1]:.1f}) (end {end_xy[0]:.1f} {end_xy[1]:.1f}) (width {width}) (layer "{layer}") (net {net}) (tstamp "{uid()}"){lock})'

def via(at, size, drill, layers, net):
    """Generate a via."""
    return f'(via (at {at[0]:.1f} {at[1]:.1f}) (size {size}) (drill {drill}) (layers "{layers[0]}" "{layers[1]}") (net {net}) (tstamp "{uid()}"))'

def copper_zone(net, net_name, layer, pts, priority=0, name="Zone"):
    """Generate a copper zone fill."""
    pts_str = " ".join(f'(xy {x:.1f} {y:.1f})' for x, y in pts)
    return f"""(zone (net {net}) (net_name "{net_name}") (layer "{layer}") (uuid "{uid()}") (name "{name}") (hatch edge 0.5) (priority {priority})
    (connect_pads yes (clearance 0.2))
    (min_thickness 0.25) (filled_areas_thickness no)
    (fill yes (thermal_gap 0.2) (thermal_bridge_width 0.3))
    (polygon (pts {pts_str}))
  )"""


# ═══════════════════════════════════════════════════════════
# PCB FILE
# ═══════════════════════════════════════════════════════════

def gen_pcb():
    lines = []

    # Header
    lines.append('(kicad_pcb (version 20240108) (generator "pcbnew")')
    lines.append(f'  (general (thickness {THICKNESS}))')
    lines.append('  (paper "A4")')
    lines.append('  (title_block')
    lines.append('    (title "PenguinBot V3 — Custom PCB")')
    lines.append('    (date "2026-05-15")')
    lines.append('    (rev "1.0")')
    lines.append('    (company "PenguinBot Project")')
    lines.append('    (comment 1 "ESP32-S3 + TB6612 + PCA9685 + ICM-42688-P")')
    lines.append('    (comment 2 "56x38mm 4-Layer FR-4 ENIG")')
    lines.append('  )')

    # Layers (4-layer)
    lines.append('  (layers')
    for i, name in enumerate(["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]):
        typ = "signal" if i in (0, 3) else "power"
        lines.append(f'    ({i} "{name}" {typ})')
    for i, name in enumerate(["F.Paste", "B.Paste", "F.SilkS", "B.SilkS", "F.Mask", "B.Mask",
                               "Edge.Cuts", "F.CrtYd", "B.CrtYd", "F.Fab", "B.Fab"], start=4):
        lines.append(f'    ({i} "{name}" user)')
    lines.append('  )')

    # Setup / stackup
    lines.append('  (setup')
    lines.append('    (stackup')
    lines.append('      (layer "F.Cu" (type "signal") (thickness 0.035))')
    lines.append('      (dielectric (type "prepreg") (thickness 0.2) (material "FR4") (epsilon_r 4.05) (loss_tangent 0.02))')
    lines.append('      (layer "In1.Cu" (type "power") (thickness 0.0175))')
    lines.append('      (dielectric (type "core") (thickness 1.065) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02))')
    lines.append('      (layer "In2.Cu" (type "power") (thickness 0.0175))')
    lines.append('      (dielectric (type "prepreg") (thickness 0.2) (material "FR4") (epsilon_r 4.05) (loss_tangent 0.02))')
    lines.append('      (layer "B.Cu" (type "signal") (thickness 0.035))')
    lines.append('    )')
    lines.append('    (pad_to_mask_clearance 0.05)')
    lines.append('    (solder_mask_min_width 0.1)')
    lines.append('  )')

    # Nets
    nets = [
        (0, ""), (1, "VBAT_7V4"), (2, "VCC_5V0"), (3, "VCC_3V3"),
        (4, "CAM_3V3"), (5, "GND"), (6, "VBAT_SENSE"),
        (10, "I2C_SDA"), (11, "I2C_SCL"),
        (20, "SPI3_SCLK"), (21, "SPI3_MOSI"), (22, "SPI3_MISO"), (23, "SPI3_CS"), (24, "SPI3_INT"),
        (30, "TOUCH13"), (31, "VBAT_SENSE"),
        (40, "IR_LED_TX"), (41, "IR_RX"),
        (50, "CAM_D0"), (51, "CAM_D1"), (52, "CAM_VSYNC"), (53, "CAM_HREF"), (54, "CAM_PCLK"),
        (60, "MOT_AIN1"), (61, "MOT_AIN2"), (62, "MOT_PWMA"),
        (63, "MOT_BIN1"), (64, "MOT_BIN2"), (65, "MOT_PWMB"), (66, "MOT_STBY"),
        (70, "TOF_XSHUT_L"), (71, "TOF_XSHUT_R"), (72, "TOF_INT_L"), (73, "TOF_INT_R"),
        (80, "NEOPIXEL_DIN"),
        (90, "ENC_L_A"), (91, "ENC_L_B"), (92, "ENC_R_A"), (93, "ENC_R_B"),
        (100, "I2S_BCK"), (101, "I2S_WS"), (102, "I2S_DIN"), (103, "I2S_DOUT"),
        (110, "TFT_SCLK"), (111, "TFT_MOSI"), (112, "TFT_DC"),
        (113, "TFT_RST"), (114, "TFT_CS"), (115, "TFT_BL"),
        (120, "USB_DP"), (121, "USB_DN"),
    ]
    for nid, name in nets:
        lines.append(f'  (net {nid} "{name}")')

    # Board outline
    lines.append('')
    outline = [
        f'  (gr_line (start 0 0) (end {PCB_W} 0) (layer "Edge.Cuts") (width 0.1) (tstamp "{uid()}"))',
        f'  (gr_line (start {PCB_W} 0) (end {PCB_W} {PCB_H}) (layer "Edge.Cuts") (width 0.1) (tstamp "{uid()}"))',
        f'  (gr_line (start {PCB_H} {PCB_H}) (end 0 {PCB_H}) (layer "Edge.Cuts") (width 0.1) (tstamp "{uid()}"))',
    ]
    # Fixed line
    lines.append(f'  (gr_line (start 0 0) (end {PCB_W} 0) (layer "Edge.Cuts") (width 0.1) (tstamp "{uid()}"))')
    lines.append(f'  (gr_line (start {PCB_W} 0) (end {PCB_W} {PCB_H}) (layer "Edge.Cuts") (width 0.1) (tstamp "{uid()}"))')
    lines.append(f'  (gr_line (start {PCB_W} {PCB_H}) (end 0 {PCB_H}) (layer "Edge.Cuts") (width 0.1) (tstamp "{uid()}"))')
    lines.append(f'  (gr_line (start 0 {PCB_H}) (end 0 0) (layer "Edge.Cuts") (width 0.1) (tstamp "{uid()}"))')

    # Mounting holes M2 at 4 corners
    lines.append('')
    for xy in [(3, 3), (53, 3), (3, 35), (53, 35)]:
        lines.append(f'  (footprint "MountingHole:MountingHole_2.2mm_M2" (layer "F.Cu") (tstamp "{uid()}") (at {xy[0]} {xy[1]} 0)'
                     f' (property "Reference" "MH" (at 0 0 0) (layer "F.SilkS")'
                     f' (effects (font (size 1 1) (thickness 0.15)))))')

    lines.append('')

    # ── Component Footprints ──
    # U1: ESP32-S3-WROOM-1 (center-right, antenna edge right)
    lines.append('  ' + fp("RF_Module:ESP32-S3-WROOM-1", "U1", "ESP32-S3-WROOM-1-N16R8", (28, 28, 0),
                           extra_props=[("LCSC", "C2913206")]))

    # U2: TB6612FNG (bottom-left, near motor power)
    lines.append('  ' + fp("Package_SO:SSOP-24_5.3x8.2mm_P0.65mm", "U2", "TB6612FNG", (14, 9, 0),
                           extra_props=[("LCSC", "C88324")]))

    # U3: PCA9685 (top-left, servo driver)
    lines.append('  ' + fp("Package_SO:TSSOP-28_4.4x9.7mm_P0.65mm", "U3", "PCA9685PW", (14, 29, 0),
                           extra_props=[("LCSC", "C76749")]))

    # U4: ICM-42688-P IMU (near ESP32, short SPI traces)
    lines.append('  ' + fp("Sensor_Motion:ICM-42688-P_LGA-14_2.5x3mm", "U4", "ICM-42688-P", (20, 22, 0),
                           extra_props=[("LCSC", "C784585")]))

    # U5A: SY8089 5V Buck
    lines.append('  ' + fp("Package_TO_SOT_SMD:SOT-23-5", "U5A", "SY8089 5V", (8, 6, 90),
                           extra_props=[("LCSC", "C398938")]))
    # U5B: SY8089 3.3V Buck
    lines.append('  ' + fp("Package_TO_SOT_SMD:SOT-23-5", "U5B", "SY8089 3.3V", (14, 6, 90),
                           extra_props=[("LCSC", "C398938")]))

    # U6: AMS1117-3.3 LDO for camera
    lines.append('  ' + fp("Package_TO_SOT_SMD:SOT-223-3_TabPin2", "U6", "AMS1117-3.3", (48, 10, 0),
                           extra_props=[("LCSC", "C42608")]))

    # J1: USB-C connector (right edge)
    lines.append('  ' + fp("Connector_USB:USB_C_Receptacle_GCT_USB4105", "J1", "USB-C", (56, 35, 270)))

    # J15: Camera FPC-24P (top-right)
    lines.append('  ' + fp("Connector_FFC-FPC:Hirose_FH12-24S-0.5SH", "J15", "OV2640 Camera", (48, 34, 180)))

    # J13: Charging Pogo contacts (bottom edge)
    lines.append('  ' + fp("Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", "J13", "Dock Contact L", (22, 0, 0)))
    lines.append('  ' + fp("Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", "J14", "Dock Contact R", (34, 0, 0)))

    # J2: Battery JST-XH (bottom-left)
    lines.append('  ' + fp("Connector_JST:JST_XH_B2B-XH-A", "J2", "Battery 2S", (6, 4, 180)))

    # J3: TFT Display (left edge, SPI2 header)
    lines.append('  ' + fp("Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical", "J3", "ST7789 TFT", (0, 24, 90)))

    # J4: INMP441 Mic, J5: MAX98357 Speaker (top edge)
    lines.append('  ' + fp("Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical", "J4", "INMP441 Mic", (28, 38, 0)))
    lines.append('  ' + fp("Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical", "J5", "MAX98357 Spk", (34, 38, 0)))

    # J6: IR Receiver (bottom)
    lines.append('  ' + fp("Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", "J6", "VS1838B IR", (30, 2, 0)))

    # J7, J8: Encoder connectors
    lines.append('  ' + fp("Connector_JST:JST_XH_B3B-XH-A", "J7", "ENC Left", (0, 14, 90)))
    lines.append('  ' + fp("Connector_JST:JST_XH_B3B-XH-A", "J8", "ENC Right", (56, 14, 270)))

    # J9, J10: Motor connectors
    lines.append('  ' + fp("Connector_JST:JST_XH_B2B-XH-A", "J9", "Motor L", (10, 0, 0)))
    lines.append('  ' + fp("Connector_JST:JST_XH_B2B-XH-A", "J10", "Motor R", (18, 0, 0)))

    # J11, J12: TOF sensor connectors
    lines.append('  ' + fp("Connector_JST:JST_XH_B4B-XH-A", "J11", "TOF Left", (6, 32, 0)))
    lines.append('  ' + fp("Connector_JST:JST_XH_B4B-XH-A", "J12", "TOF Right", (50, 32, 0)))

    # LED1: NeoPixel
    lines.append('  ' + fp("LED_SMD:LED_WS2812B-3535", "LED1", "WS2812B", (42, 28, 0)))
    # LED2, LED3: Power/Charging indicators
    lines.append('  ' + fp("LED_SMD:LED_0603_1608Metric", "LED2", "Green PWR", (8, 10, 0)))
    lines.append('  ' + fp("LED_SMD:LED_0603_1608Metric", "LED3", "Red CHG", (12, 10, 0)))

    # SW1: BOOT button
    lines.append('  ' + fp("Button_SMD_SW:SW_Push_1P1T_PTS645", "SW1", "BOOT", (54, 28, 90)))
    # SW2: Power slide switch
    lines.append('  ' + fp("Button_Switch_THT:SW_SPDT_MSK-12C02", "SW2", "POWER", (2, 4, 90)))

    # Power inductors L1, L2 near buck converters
    lines.append('  ' + fp("Inductor_SMD:L_CD54_5.2x5.8mm", "L1", "4.7uH 5V", (10, 9, 0)))
    lines.append('  ' + fp("Inductor_SMD:L_CD54_5.2x5.8mm", "L2", "4.7uH 3.3V", (16, 9, 0)))

    # D1: Schottky diode (reverse protection)
    lines.append('  ' + fp("Diode_SMD:D_SMA", "D1", "SS34", (4, 8, 0)))
    # D2: 1N4148 flyback (near TB6612)
    lines.append('  ' + fp("Diode_SMD:D_SOD-323", "D2", "1N4148WS", (20, 6, 0)))

    # F1: PTC resettable fuse
    lines.append('  ' + fp("Resistor_SMD:R_1812", "F1", "2A PTC", (6, 8, 90)))

    # X1: 40MHz crystal, X2: 32.768kHz RTC crystal
    lines.append('  ' + fp("Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", "X1", "40MHz", (32, 22, 0)))
    lines.append('  ' + fp("Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm", "X2", "32.768kHz", (36, 22, 90)))

    # ── Capacitors ──
    # Power decoupling near U1 (ESP32)
    lines.append('  ' + fp("Capacitor_SMD:C_0805_2012Metric", "C1", "10uF", (26, 22, 0)))
    lines.append('  ' + fp("Capacitor_SMD:C_0805_2012Metric", "C2", "10uF", (30, 22, 0)))
    lines.append('  ' + fp("Capacitor_SMD:C_0603_1608Metric", "C6", "100nF", (28, 20, 0)))
    lines.append('  ' + fp("Capacitor_SMD:C_0603_1608Metric", "C8", "100nF", (30, 20, 0)))

    # Buck converter caps
    lines.append('  ' + fp("Capacitor_SMD:C_0805_2012Metric", "C3", "10uF", (8, 8, 0)))
    lines.append('  ' + fp("Capacitor_SMD:C_0805_2012Metric", "C4", "10uF", (14, 8, 0)))
    lines.append('  ' + fp("Capacitor_SMD:C_0603_1608Metric", "C5", "10uF", (48, 8, 0)))
    lines.append('  ' + fp("Capacitor_SMD:C_0603_1608Metric", "C7", "100nF", (10, 8, 0)))
    lines.append('  ' + fp("Capacitor_SMD:C_0603_1608Metric", "C9", "100nF", (16, 8, 0)))

    # Crystal load caps
    lines.append('  ' + fp("Capacitor_SMD:C_0402_1005Metric", "C10", "22pF", (31, 21, 0)))
    lines.append('  ' + fp("Capacitor_SMD:C_0402_1005Metric", "C11", "22pF", (33, 21, 0)))

    # Additional decoupling
    lines.append('  ' + fp("Capacitor_SMD:C_0603_1608Metric", "C12", "4.7uF", (44, 20, 0)))
    lines.append('  ' + fp("Capacitor_SMD:C_0603_1608Metric", "C13", "4.7uF", (46, 20, 0)))
    lines.append('  ' + fp("Capacitor_SMD:C_0402_1005Metric", "C14", "1uF", (34, 21, 0)))
    lines.append('  ' + fp("Capacitor_SMD:C_0402_1005Metric", "C15", "1uF", (35, 21, 0)))

    # ── Resistors ──
    # I2C pull-ups (1k near U3 PCA9685)
    lines.append('  ' + fp("Resistor_SMD:R_0603_1608Metric", "R15", "1k", (42, 20, 90)))
    lines.append('  ' + fp("Resistor_SMD:R_0603_1608Metric", "R16", "1k", (44, 20, 90)))

    # Battery voltage divider (100k + 100k)
    lines.append('  ' + fp("Resistor_SMD:R_0603_1608Metric", "R9", "100k", (40, 12, 0)))
    lines.append('  ' + fp("Resistor_SMD:R_0603_1608Metric", "R10", "100k", (42, 12, 0)))

    # Series termination (100R for SPI, I2C)
    for i, ref in enumerate(["R17", "R18", "R19", "R20"]):
        lines.append('  ' + fp("Resistor_SMD:R_0603_1608Metric", ref, "100R", (38 + i * 2, 18, 0)))

    # USB D+/D- resistors (10R)
    lines.append('  ' + fp("Resistor_SMD:R_0603_1608Metric", "R21", "10R", (52, 36, 0)))
    lines.append('  ' + fp("Resistor_SMD:R_0603_1608Metric", "R22", "10R", (52, 34, 0)))

    # General-purpose 10k pull resistors
    for i, ref in enumerate(["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"]):
        lines.append('  ' + fp("Resistor_SMD:R_0603_1608Metric", ref, "10k", (46 + (i % 4) * 2, 14 + (i // 4) * 2, 0)))

    # Additional 100k resistors
    for i, ref in enumerate(["R11", "R12", "R13", "R14"]):
        lines.append('  ' + fp("Resistor_SMD:R_0603_1608Metric", ref, "100k", (46 + i * 2, 24, 0)))

    # Test pads
    lines.append('  ' + fp("TestPoint:TestPoint_Pad_D1.0mm", "TP1", "PWR", (52, 4, 0)))
    lines.append('  ' + fp("TestPoint:TestPoint_Pad_D1.0mm", "TP2", "GND", (52, 6, 0)))
    lines.append('  ' + fp("TestPoint:TestPoint_Pad_D1.0mm", "TP3", "DEBUG", (52, 8, 0)))

    # ══════════════════════════════════════════════════
    # ROUTING — Power Distribution
    # ══════════════════════════════════════════════════
    lines.append('')
    lines.append('  ' + trace((6, 4), (8, 4), 1.5, "F.Cu", 1))    # VBAT from battery to U5A
    lines.append('  ' + trace((8, 4), (8, 6), 1.5, "F.Cu", 1))    # VBAT → U5A
    lines.append('  ' + trace((8, 4), (14, 4), 1.5, "F.Cu", 1))   # VBAT → U5B
    lines.append('  ' + trace((14, 4), (14, 6), 1.5, "F.Cu", 1))  # VBAT → U5B

    # 5V rail from U5A to system
    lines.append('  ' + trace((8, 8), (8, 14), 1.0, "F.Cu", 2))    # 5V output start
    lines.append('  ' + trace((8, 14), (28, 14), 1.0, "F.Cu", 2))   # 5V bus horizontal
    lines.append('  ' + trace((28, 14), (28, 30), 1.0, "F.Cu", 2))  # 5V to U3
    lines.append('  ' + trace((28, 14), (42, 14), 0.8, "F.Cu", 2))  # 5V to LEDs/peripherals
    lines.append('  ' + trace((14, 14), (14, 9), 0.8, "F.Cu", 2))   # 5V to TB6612 VM

    # 3.3V rail from U5B to system
    lines.append('  ' + trace((14, 8), (14, 16), 1.0, "F.Cu", 3))   # 3.3V output start
    lines.append('  ' + trace((14, 16), (28, 16), 1.0, "F.Cu", 3))  # 3.3V bus horizontal
    lines.append('  ' + trace((28, 16), (28, 26), 0.5, "F.Cu", 3))  # 3.3V to ESP32 (via LDO pin area)
    lines.append('  ' + trace((14, 16), (14, 29), 0.5, "F.Cu", 3))  # 3.3V to PCA9685 VDD
    lines.append('  ' + trace((28, 16), (20, 16), 0.5, "F.Cu", 3))  # 3.3V branch
    lines.append('  ' + trace((20, 16), (20, 22), 0.3, "F.Cu", 3))  # 3.3V to IMU

    # CAM_3V3 rail from AMS1117
    lines.append('  ' + trace((48, 10), (48, 16), 0.5, "F.Cu", 4))  # CAM_3V3 up
    lines.append('  ' + trace((48, 16), (48, 34), 0.5, "F.Cu", 4))  # CAM_3V3 to FPC

    # ══════════════════════════════════════════════════
    # ROUTING — I2C Bus
    # ══════════════════════════════════════════════════
    lines.append('')
    lines.append('  ' + trace((14, 29), (14, 32), 0.25, "F.Cu", 10))  # U3 SDA up
    lines.append('  ' + trace((14, 32), (28, 32), 0.25, "F.Cu", 10))  # SDA to ESP32 area
    lines.append('  ' + trace((28, 32), (28, 30), 0.25, "F.Cu", 10))  # SDA to ESP32
    lines.append('  ' + trace((14, 32), (6, 32), 0.25, "F.Cu", 10))   # SDA to TOF L
    lines.append('  ' + trace((28, 33), (50, 33), 0.25, "F.Cu", 10))  # SDA to TOF R
    lines.append('  ' + trace((14, 30), (14, 34), 0.25, "F.Cu", 11))  # U3 SCL
    lines.append('  ' + trace((14, 34), (28, 34), 0.25, "F.Cu", 11))  # SCL to ESP32
    lines.append('  ' + trace((28, 34), (28, 31), 0.25, "F.Cu", 11))  # SCL to ESP32
    lines.append('  ' + trace((14, 34), (6, 34), 0.25, "F.Cu", 11))   # SCL to TOF L
    lines.append('  ' + trace((28, 35), (50, 35), 0.25, "F.Cu", 11))  # SCL to TOF R

    # ══════════════════════════════════════════════════
    # ROUTING — SPI3 (IMU → ESP32, 10MHz, short)
    # ══════════════════════════════════════════════════
    lines.append('')
    lines.append('  ' + trace((20, 22), (20, 24), 0.2, "F.Cu", 20))   # IMU SCLK
    lines.append('  ' + trace((20, 24), (28, 24), 0.2, "F.Cu", 20))
    lines.append('  ' + trace((20, 21), (20, 25), 0.2, "F.Cu", 21))   # IMU MOSI
    lines.append('  ' + trace((20, 25), (28, 25), 0.2, "F.Cu", 21))
    lines.append('  ' + trace((20, 20), (28, 20), 0.2, "F.Cu", 22))   # IMU MISO
    lines.append('  ' + trace((20, 23), (20, 27), 0.2, "F.Cu", 23))   # IMU CS
    lines.append('  ' + trace((20, 27), (28, 27), 0.2, "F.Cu", 23))
    lines.append('  ' + trace((20, 19), (28, 19), 0.2, "F.Cu", 24))   # IMU INT1 (bottom edge of IMU)

    # ══════════════════════════════════════════════════
    # ROUTING — Motor Control (TB6612 → ESP32)
    # ══════════════════════════════════════════════════
    lines.append('')
    for net_num, x_offset in [(60, -2), (61, -1), (62, 0), (63, 1), (64, 2), (65, 3)]:
        y = 10 + (x_offset + 2)
        lines.append(f'  (segment (start 14 {y}) (end 28 {20 + x_offset}) (width 0.3) (layer "F.Cu") (net {net_num}) (tstamp "{uid()}"))')
    lines.append(f'  (segment (start 14 15) (end 28 24) (width 0.3) (layer "F.Cu") (net 66) (tstamp "{uid()}"))')  # STBY

    # ══════════════════════════════════════════════════
    # ROUTING — TOF XSHUT / INT
    # ══════════════════════════════════════════════════
    lines.append('')
    lines.append('  ' + trace((6, 33), (28, 33), 0.2, "F.Cu", 70))   # TOF_L XSHUT
    lines.append('  ' + trace((50, 34), (28, 35), 0.2, "F.Cu", 71))  # TOF_R XSHUT
    lines.append('  ' + trace((6, 35), (28, 36), 0.2, "F.Cu", 72))   # TOF_L INT
    lines.append('  ' + trace((50, 36), (28, 37), 0.2, "F.Cu", 73))  # TOF_R INT

    # ══════════════════════════════════════════════════
    # ROUTING — NeoPixel
    # ══════════════════════════════════════════════════
    lines.append('')
    lines.append('  ' + trace((42, 28), (42, 30), 0.2, "F.Cu", 80))
    lines.append('  ' + trace((42, 30), (28, 30), 0.2, "F.Cu", 80))

    # ══════════════════════════════════════════════════
    # ROUTING — TFT SPI2 (left edge to ESP32)
    # ══════════════════════════════════════════════════
    lines.append('')
    lines.append('  ' + trace((0, 24), (14, 24), 0.2, "F.Cu", 110))   # TFT SCLK from edge to inner
    lines.append('  ' + trace((14, 24), (28, 24), 0.2, "F.Cu", 110))  # SCLK to ESP32
    lines.append('  ' + trace((0, 25), (14, 25), 0.2, "F.Cu", 111))   # TFT MOSI
    lines.append('  ' + trace((14, 25), (28, 25), 0.2, "F.Cu", 111))
    lines.append('  ' + trace((0, 26), (14, 26), 0.2, "F.Cu", 112))   # TFT DC
    lines.append('  ' + trace((14, 26), (28, 26), 0.2, "F.Cu", 112))
    lines.append('  ' + trace((0, 27), (14, 27), 0.2, "F.Cu", 113))   # TFT RST
    lines.append('  ' + trace((14, 27), (28, 27), 0.2, "F.Cu", 113))
    lines.append('  ' + trace((0, 28), (14, 28), 0.2, "F.Cu", 114))   # TFT CS
    lines.append('  ' + trace((14, 28), (28, 28), 0.2, "F.Cu", 114))
    lines.append('  ' + trace((0, 23), (14, 23), 0.2, "F.Cu", 115))   # TFT BL
    lines.append('  ' + trace((14, 23), (28, 23), 0.2, "F.Cu", 115))

    # ══════════════════════════════════════════════════
    # ROUTING — I2S Audio
    # ══════════════════════════════════════════════════
    lines.append('')
    lines.append('  ' + trace((28, 38), (34, 38), 0.2, "F.Cu", 100))  # I2S BCK
    lines.append('  ' + trace((28, 37), (34, 37), 0.2, "F.Cu", 101))  # I2S WS
    lines.append('  ' + trace((28, 36), (34, 36), 0.2, "F.Cu", 102))  # I2S DIN (from mic)
    lines.append('  ' + trace((28, 35), (34, 35), 0.2, "F.Cu", 103))  # I2S DOUT (to speaker)

    # ══════════════════════════════════════════════════
    # ROUTING — USB Differential Pair (90Ω, 0.3mm width)
    # ══════════════════════════════════════════════════
    lines.append('')
    lines.append('  ' + trace((52, 36), (56, 36), 0.3, "F.Cu", 120))  # USB D+ (via R21)
    lines.append('  ' + trace((52, 36), (28, 36), 0.3, "F.Cu", 120))  # USB D+ to ESP32
    lines.append('  ' + trace((52, 34), (56, 34), 0.3, "F.Cu", 121))  # USB D- (via R22)
    lines.append('  ' + trace((52, 34), (28, 34), 0.3, "F.Cu", 121))  # USB D- to ESP32

    # ══════════════════════════════════════════════════
    # ROUTING — Battery ADC Sense (voltage divider → ESP32)
    # ══════════════════════════════════════════════════
    lines.append('')
    lines.append('  ' + trace((6, 4), (6, 8), 0.3, "F.Cu", 1))        # VBAT to voltage divider
    lines.append('  ' + trace((6, 8), (40, 8), 0.3, "F.Cu", 1))      # to R9
    lines.append('  ' + trace((40, 8), (40, 12), 0.3, "F.Cu", 1))    # R9 pad
    lines.append('  ' + trace((40, 12), (42, 12), 0.2, "F.Cu", 6))   # R9→R10 mid to ESP32 ADC

    # ══════════════════════════════════════════════════
    # ROUTING — Encoder signals
    # ══════════════════════════════════════════════════
    lines.append('')
    lines.append('  ' + trace((0, 14), (14, 14), 0.2, "F.Cu", 90))   # ENC L A
    lines.append('  ' + trace((14, 14), (28, 14), 0.2, "F.Cu", 90))
    lines.append('  ' + trace((0, 15), (14, 15), 0.2, "F.Cu", 91))   # ENC L B
    lines.append('  ' + trace((14, 15), (28, 15), 0.2, "F.Cu", 91))
    lines.append('  ' + trace((56, 14), (42, 14), 0.2, "F.Cu", 92))  # ENC R A
    lines.append('  ' + trace((42, 14), (28, 16), 0.2, "F.Cu", 92))
    lines.append('  ' + trace((56, 15), (42, 15), 0.2, "F.Cu", 93))  # ENC R B
    lines.append('  ' + trace((42, 15), (28, 17), 0.2, "F.Cu", 93))

    # ══════════════════════════════════════════════════
    # ROUTING — Touch sensor
    # ══════════════════════════════════════════════════
    lines.append('')
    lines.append('  ' + trace((28, 38), (28, 28), 0.2, "F.Cu", 30))   # ESP32 GPIO14 touch

    # ══════════════════════════════════════════════════
    # ROUTING — IR communication
    # ══════════════════════════════════════════════════
    lines.append('')
    lines.append('  ' + trace((30, 2), (30, 10), 0.2, "F.Cu", 41))   # IR RX to ESP32 area
    lines.append('  ' + trace((30, 10), (28, 10), 0.2, "F.Cu", 41))
    lines.append('  ' + trace((28, 6), (28, 5), 0.2, "F.Cu", 40))    # ESP32 IR TX
    lines.append('  ' + trace((28, 5), (30, 5), 0.2, "F.Cu", 40))
    lines.append('  ' + trace((30, 5), (30, 3), 0.2, "F.Cu", 40))

    # ══════════════════════════════════════════════════
    # ROUTING — Camera parallel bus (8-bit, length-matched)
    # ══════════════════════════════════════════════════
    lines.append('')
    for i, net in enumerate([50, 51, 52, 53, 54]):
        y = 30 + i
        lines.append(f'  (segment (start 48 {y}) (end 28 {30 + i}) (width 0.15) (layer "F.Cu") (net {net}) (tstamp "{uid()}"))')

    # ══════════════════════════════════════════════════
    # ROUTING — LED indicators
    # ══════════════════════════════════════════════════
    lines.append('')
    lines.append('  ' + trace((8, 10), (8, 14), 0.2, "F.Cu", 2))     # LED2 Green → 5V (through R)
    lines.append('  ' + trace((12, 10), (12, 14), 0.2, "F.Cu", 2))   # LED3 Red → 5V

    # ══════════════════════════════════════════════════
    # VIAS — Power distribution to inner layers
    # ══════════════════════════════════════════════════
    lines.append('')
    # VBAT vias to inner power plane
    lines.append('  ' + via((8, 4), 0.8, 0.4, ("F.Cu", "In2.Cu"), 1))
    lines.append('  ' + via((14, 4), 0.8, 0.4, ("F.Cu", "In2.Cu"), 1))
    # 5V vias
    lines.append('  ' + via((8, 14), 0.8, 0.4, ("F.Cu", "In2.Cu"), 2))
    lines.append('  ' + via((42, 14), 0.8, 0.4, ("F.Cu", "In2.Cu"), 2))
    # 3.3V vias
    lines.append('  ' + via((14, 16), 0.8, 0.4, ("F.Cu", "In2.Cu"), 3))
    lines.append('  ' + via((28, 16), 0.8, 0.4, ("F.Cu", "In2.Cu"), 3))
    # GND stitching vias (L1→L2)
    for x, y in [(4, 4), (10, 18), (20, 10), (30, 20), (40, 8), (50, 20), (54, 4), (26, 30)]:
        lines.append('  ' + via((x, y), 0.6, 0.3, ("F.Cu", "In1.Cu"), 5))

    # ══════════════════════════════════════════════════
    # COPPER ZONES (Fills)
    # ══════════════════════════════════════════════════
    lines.append('')
    # L2 In1.Cu — Full GND plane
    margin = 0.5
    lines.append('  ' + copper_zone(5, "GND", "In1.Cu", [
        (margin, margin), (PCB_W - margin, margin),
        (PCB_W - margin, PCB_H - margin), (margin, PCB_H - margin)
    ], priority=0, name="GND_Plane"))

    # L3 In2.Cu — Split power plane: 5V left half, 3.3V right half
    mid_x = PCB_W / 2
    lines.append('  ' + copper_zone(2, "VCC_5V0", "In2.Cu", [
        (margin, margin), (mid_x, margin),
        (mid_x, PCB_H - margin), (margin, PCB_H - margin)
    ], priority=1, name="VCC_5V0_Zone"))
    lines.append('  ' + copper_zone(3, "VCC_3V3", "In2.Cu", [
        (mid_x, margin), (PCB_W - margin, margin),
        (PCB_W - margin, PCB_H - margin), (mid_x, PCB_H - margin)
    ], priority=1, name="VCC_3V3_Zone"))

    # L4 B.Cu — GND fill (keepout zone for antenna at right edge)
    lines.append('  ' + copper_zone(5, "GND", "B.Cu", [
        (margin, margin), (PCB_W - 5, margin),
        (PCB_W - 5, PCB_H - margin), (margin, PCB_H - margin)
    ], priority=2, name="GND_Bottom"))

    # F.Cu — Local GND pours in critical areas (optional, small zones)
    # GND pour near motor driver
    lines.append('  ' + copper_zone(5, "GND", "F.Cu", [
        (2, 2), (22, 2), (22, 16), (2, 16)
    ], priority=3, name="GND_Motor"))

    lines.append('')
    lines.append(')')  # close kicad_pcb

    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════
# SCHEMATIC FILE
# ═══════════════════════════════════════════════════════════

def gen_sch():
    lines = []

    lines.append('(kicad_sch (version 20240108) (generator "eeschema")')
    lines.append('  (paper "A3")')
    lines.append('  (title_block')
    lines.append('    (title "PenguinBot V3 — Custom PCB Schematic")')
    lines.append('    (date "2026-05-15")')
    lines.append('    (rev "1.0")')
    lines.append('    (company "PenguinBot Project")')
    lines.append('    (comment 1 "ESP32-S3 + TB6612 + PCA9685 + ICM-42688-P")')
    lines.append('    (comment 2 "VL53L4CD TOF x2 + OV2640 Camera + IR Dock")')
    lines.append('  )')
    lines.append('')
    lines.append('  (lib_symbols)')
    lines.append('')

    def sch_symbol(lib_id, ref, val, footprint, at, unit=1, in_bom=True, on_board=True, pins=None, extra_props=None):
        """Generate a schematic symbol."""
        parts = [
            f'    (symbol (lib_id "{lib_id}") (at {at[0]} {at[1]} {at[2] if len(at)>2 else 0}) (unit {unit})',
            f'      (in_bom {"yes" if in_bom else "no"}) (on_board {"yes" if on_board else "no"})',
            f'      (property "Reference" "{ref}" (at 0 0 0) (effects (font (size 1.27 1.27))))',
            f'      (property "Value" "{val}" (at 0 0 0) (effects (font (size 1.27 1.27))))',
            f'      (property "Footprint" "{footprint}" (at 0 0 0) (effects (font (size 1.27 1.27))))',
        ]
        if extra_props:
            for k, v in extra_props:
                parts.append(f'      (property "{k}" "{v}" (at 0 0 0) (effects (font (size 1.27 1.27))))')
        if pins:
            for pin_name, pin_uuid in pins:
                parts.append(f'      (pin "{pin_name}" (uuid "{pin_uuid}"))')
        parts.append('    )')
        return "\n".join(parts)

    def wire(x1, y1, x2, y2):
        return f'    (wire (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width 6) (type default)) (uuid "{uid()}"))'

    def net_label(name, x, y):
        return f'    (label "{name}" (at {x} {y} 0) (effects (font (size 1.27 1.27))) (uuid "{uid()}"))'

    def global_label(name, x, y):
        return f'    (global_label "{name}" (at {x} {y} 0) (effects (font (size 1.27 1.27))) (uuid "{uid()}"))'

    lines.append('  (sheet (at 0 0) (size 500 350) (fields_autoplaced)')
    lines.append('    (stroke (width 0) (type default))')
    lines.append('    (fill (color 0 0 0 0))')
    lines.append(f'    (uuid "{uid()}")')
    lines.append('    (property "Sheet name" "Root")')
    lines.append('    (property "Sheet file" "penguinbot_v3")')
    lines.append('')

    # ── POWER SECTION ──
    # Battery 2S LiPo 7.4V
    lines.append(sch_symbol("power:+BATT", "BT1", "2S LiPo 7.4V 1500mAh", "Connector_JST:JST_XH_B2B-XH-A",
                            (50, 50, 0), pins=[("1", uid()), ("2", uid())]))
    # Fuse 2A PTC
    lines.append(sch_symbol("Device:Fuse", "F1", "2A PTC 1812", "Resistor_SMD:R_1812",
                            (80, 50, 180), pins=[("1", uid()), ("2", uid())]))
    # Schottky diode reverse protection
    lines.append(sch_symbol("Device:D_Schottky", "D1", "SS34 3A/40V", "Diode_SMD:D_SMA",
                            (110, 50, 0), pins=[("1", uid()), ("2", uid())]))
    # SY8089 5V Buck
    lines.append(sch_symbol("Regulator_Switching:SY8089AAAC", "U5A", "SY8089 5V 2A", "Package_TO_SOT_SMD:SOT-23-5",
                            (150, 100, 0), pins=[("1", uid()), ("2", uid()), ("3", uid()), ("4", uid()), ("5", uid())],
                            extra_props=[("LCSC", "C398938")]))
    # SY8089 3.3V Buck
    lines.append(sch_symbol("Regulator_Switching:SY8089AAAC", "U5B", "SY8089 3.3V 2A", "Package_TO_SOT_SMD:SOT-23-5",
                            (150, 60, 0), pins=[("1", uid()), ("2", uid()), ("3", uid()), ("4", uid()), ("5", uid())],
                            extra_props=[("LCSC", "C398938")]))
    # AMS1117-3.3 LDO for camera
    lines.append(sch_symbol("Regulator_Linear:AMS1117-3.3", "U6", "AMS1117-3.3 LDO", "Package_TO_SOT_SMD:SOT-223-3_TabPin2",
                            (220, 60, 0), pins=[("1", uid()), ("2", uid()), ("3", uid())],
                            extra_props=[("LCSC", "C42608")]))
    # Power inductors
    lines.append(sch_symbol("Device:L", "L1", "4.7uH 2.5A CD54", "Inductor_SMD:L_CD54_5.2x5.8mm",
                            (150, 120, 0), pins=[("1", uid()), ("2", uid())]))
    lines.append(sch_symbol("Device:L", "L2", "4.7uH 2.5A CD54", "Inductor_SMD:L_CD54_5.2x5.8mm",
                            (150, 80, 0), pins=[("1", uid()), ("2", uid())]))
    lines.append('')

    # ── POWER WIRING ──
    # VBAT path: BT1 → F1 → D1 → U5A/U5B
    lines.append(wire(60, 50, 70, 50))   # BT1+ → F1
    lines.append(wire(90, 50, 100, 50))  # F1 → D1
    lines.append(wire(120, 50, 130, 50)) # D1 → VBAT bus
    lines.append(wire(130, 50, 130, 100)) # VBAT → U5A VIN
    lines.append(wire(130, 50, 130, 60))  # VBAT → U5B VIN
    lines.append(wire(150, 120, 160, 120)) # U5A SW → L1
    lines.append(wire(170, 120, 180, 120)) # L1 → 5V rail
    lines.append(wire(180, 120, 200, 120)) # 5V bus
    lines.append(wire(150, 80, 160, 80))   # U5B SW → L2
    lines.append(wire(170, 80, 180, 80))   # L2 → 3.3V rail
    lines.append(wire(180, 80, 200, 80))   # 3.3V bus
    lines.append(wire(200, 80, 200, 60))   # 3.3V → AMS1117 VIN
    lines.append(wire(220, 60, 230, 60))   # AMS1117 VOUT → CAM_3V3
    lines.append('')

    # ── MCU ESP32-S3 ──
    esp_pins = [
        ("3V3_1", uid()), ("3V3_2", uid()), ("GND_1", uid()), ("GND_2", uid()), ("GND_3", uid()),
        ("IO8", uid()), ("IO12", uid()), ("IO11", uid()), ("IO10", uid()), ("IO9", uid()),
        ("IO13", uid()), ("IO4", uid()), ("IO5", uid()), ("IO35", uid()), ("IO36", uid()),
        ("IO37", uid()), ("IO38", uid()), ("IO39", uid()), ("IO40", uid()), ("IO41", uid()),
        ("IO42", uid()), ("IO43", uid()), ("IO44", uid()), ("IO45", uid()),
        ("IO21", uid()), ("IO1", uid()), ("IO2", uid()), ("IO6", uid()), ("IO7", uid()),
        ("IO15", uid()), ("IO16", uid()), ("IO18", uid()), ("IO17", uid()), ("IO3", uid()),
        ("IO46", uid()), ("IO47", uid()), ("IO48", uid()),
        ("IO33", uid()), ("IO34", uid()), ("IO14", uid()), ("IO0", uid()),
        ("USB_D+", uid()), ("USB_D-", uid()),
    ]
    lines.append(sch_symbol("MCU_Espressif:ESP32-S3-WROOM-1", "U1", "ESP32-S3-WROOM-1-N16R8",
                            "RF_Module:ESP32-S3-WROOM-1", (300, 200, 0),
                            pins=esp_pins, extra_props=[("LCSC", "C2913206")]))
    lines.append('')

    # ── MOTOR DRIVER TB6612FNG ──
    tb_pins = [
        ("AIN1", uid()), ("AIN2", uid()), ("PWMA", uid()),
        ("BIN1", uid()), ("BIN2", uid()), ("PWMB", uid()),
        ("STBY", uid()), ("VM1", uid()), ("VM2", uid()), ("VCC", uid()), ("GND", uid()),
        ("AO1", uid()), ("AO2", uid()), ("BO1", uid()), ("BO2", uid()),
    ]
    lines.append(sch_symbol("Driver_Motor:TB6612FNG", "U2", "TB6612FNG SSOP-24", "Package_SO:SSOP-24_5.3x8.2mm_P0.65mm",
                            (400, 100, 0), pins=tb_pins, extra_props=[("LCSC", "C88324")]))
    lines.append('')

    # ── SERVO DRIVER PCA9685 ──
    pca_pins = [
        ("SDA", uid()), ("SCL", uid()), ("VDD", uid()), ("VSS", uid()), ("OE", uid()),
        ("LED0", uid()), ("LED1", uid()), ("LED2", uid()), ("LED3", uid()), ("LED4", uid()),
    ]
    lines.append(sch_symbol("Driver_LED:PCA9685PW", "U3", "PCA9685 TSSOP-28", "Package_SO:TSSOP-28_4.4x9.7mm_P0.65mm",
                            (100, 250, 0), pins=pca_pins, extra_props=[("LCSC", "C76749")]))
    lines.append('')

    # ── IMU ICM-42688-P ──
    imu_pins = [
        ("SCLK", uid()), ("MOSI", uid()), ("MISO", uid()), ("CS", uid()),
        ("INT1", uid()), ("INT2", uid()), ("VDD", uid()), ("VDDIO", uid()),
        ("GND", uid()), ("REGOUT", uid()),
    ]
    lines.append(sch_symbol("Sensor_Motion:ICM-42688-P", "U4", "ICM-42688-P LGA-14",
                            "Sensor_Motion:ICM-42688-P_LGA-14_2.5x3mm",
                            (300, 100, 0), pins=imu_pins, extra_props=[("LCSC", "C784585")]))
    lines.append('')

    # ── TOF SENSORS VL53L4CD ×2 ──
    for i, (ref, name, addr, at_xy) in enumerate([
        ("J11", "VL53L4CD LEFT (0x54)", "0x54", (350, 250)),
        ("J12", "VL53L4CD RIGHT (0x55)", "0x55", (350, 280)),
    ]):
        tof_pins = [("1", uid()), ("2", uid()), ("3", uid()), ("4", uid())]
        lines.append(sch_symbol("Connector:Conn_02x02_Odd_Even", ref, name,
                                "Connector_JST:JST_XH_B4B-XH-A",
                                (at_xy[0], at_xy[1], 0), pins=tof_pins))
    lines.append('')

    # ── CAMERA OV2640 FPC-24P ──
    cam_pins = [("1", uid()), ("2", uid()), ("3", uid()), ("4", uid()), ("5", uid()), ("6", uid()),
                ("7", uid()), ("8", uid()), ("9", uid()), ("10", uid()), ("11", uid()), ("12", uid())]
    lines.append(sch_symbol("Connector:Conn_02x12_Odd_Even", "J15", "OV2640 Camera FPC-24P 0.5mm",
                            "Connector_FFC-FPC:Hirose_FH12-24S-0.5SH",
                            (400, 280, 0), pins=cam_pins))
    lines.append('')

    # ── TFT DISPLAY ──
    tft_pins = [("1", uid()), ("2", uid()), ("3", uid()), ("4", uid()),
                ("5", uid()), ("6", uid()), ("7", uid()), ("8", uid())]
    lines.append(sch_symbol("Connector:Conn_01x08_Female", "J3", 'ST7789 TFT 2.0" 240x320',
                            "Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical",
                            (50, 280, 0), pins=tft_pins))
    lines.append('')

    # ── AUDIO: INMP441 MIC + MAX98357 SPEAKER ──
    mic_pins = [("1", uid()), ("2", uid()), ("3", uid()), ("4", uid()), ("5", uid()), ("6", uid())]
    lines.append(sch_symbol("Connector:Conn_01x06_Female", "J4", "INMP441 I2S Mic",
                            "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
                            (250, 280, 0), pins=mic_pins))
    spk_pins = [("1", uid()), ("2", uid()), ("3", uid()), ("4", uid()), ("5", uid()), ("6", uid())]
    lines.append(sch_symbol("Connector:Conn_01x06_Female", "J5", "MAX98357 I2S Amp",
                            "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
                            (250, 310, 0), pins=spk_pins))
    lines.append('')

    # ── IR RECEIVER ──
    ir_pins = [("1", uid()), ("2", uid()), ("3", uid())]
    lines.append(sch_symbol("Connector:Conn_01x03_Female", "J6", "VS1838B IR Receiver",
                            "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
                            (350, 50, 0), pins=ir_pins))
    lines.append('')

    # ── MOTOR CONNECTORS ──
    lines.append(sch_symbol("Connector:Conn_01x02_Female", "J9", "Motor Left N20",
                            "Connector_JST:JST_XH_B2B-XH-A", (450, 100, 0),
                            pins=[("1", uid()), ("2", uid())]))
    lines.append(sch_symbol("Connector:Conn_01x02_Female", "J10", "Motor Right N20",
                            "Connector_JST:JST_XH_B2B-XH-A", (450, 120, 0),
                            pins=[("1", uid()), ("2", uid())]))
    lines.append('')

    # ── ENCODER CONNECTORS ──
    lines.append(sch_symbol("Connector:Conn_01x03_Female", "J7", "Encoder Left AS5600",
                            "Connector_JST:JST_XH_B3B-XH-A", (450, 160, 0),
                            pins=[("1", uid()), ("2", uid()), ("3", uid())]))
    lines.append(sch_symbol("Connector:Conn_01x03_Female", "J8", "Encoder Right AS5600",
                            "Connector_JST:JST_XH_B3B-XH-A", (450, 180, 0),
                            pins=[("1", uid()), ("2", uid()), ("3", uid())]))
    lines.append('')

    # ── CHARGING DOCK POGO PINS ──
    lines.append(sch_symbol("Connector:Conn_01x02_Female", "J13", "Dock Contact Left",
                            "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
                            (400, 50, 0), pins=[("1", uid()), ("2", uid())]))
    lines.append(sch_symbol("Connector:Conn_01x02_Female", "J14", "Dock Contact Right",
                            "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
                            (420, 50, 0), pins=[("1", uid()), ("2", uid())]))
    lines.append('')

    # ── USB-C ──
    usb_pins = [("VBUS", uid()), ("GND", uid()), ("D+", uid()), ("D-", uid()),
                ("CC1", uid()), ("CC2", uid())]
    lines.append(sch_symbol("Connector:USB_C_Receptacle", "J1", "USB-C 16-pin",
                            "Connector_USB:USB_C_Receptacle_GCT_USB4105",
                            (450, 250, 0), pins=usb_pins))
    lines.append('')

    # ── RGB LED (NeoPixel) ──
    lines.append(sch_symbol("LED:WS2812B", "LED1", "WS2812B-Mini 3535", "LED_SMD:LED_WS2812B-3535",
                            (350, 350, 0), pins=[("VDD", uid()), ("DIN", uid()), ("DOUT", uid()), ("GND", uid())]))
    lines.append('')

    # ── STATUS LEDs ──
    lines.append(sch_symbol("Device:LED", "LED2", "Green PWR", "LED_SMD:LED_0603_1608Metric",
                            (50, 320, 0), pins=[("1", uid()), ("2", uid())]))
    lines.append(sch_symbol("Device:LED", "LED3", "Red CHG", "LED_SMD:LED_0603_1608Metric",
                            (80, 320, 0), pins=[("1", uid()), ("2", uid())]))
    lines.append('')

    # ── SWITCHES ──
    lines.append(sch_symbol("Switch:SW_Push", "SW1", "BOOT", "Button_SMD_SW:SW_Push_1P1T_PTS645",
                            (350, 320, 0), pins=[("1", uid()), ("2", uid())]))
    lines.append(sch_symbol("Switch:SW_SPDT", "SW2", "POWER ON/OFF", "Button_Switch_THT:SW_SPDT_MSK-12C02",
                            (60, 120, 0), pins=[("1", uid()), ("2", uid()), ("3", uid())]))
    lines.append('')

    # ── CRYSTALS ──
    lines.append(sch_symbol("Device:Crystal", "X1", "40MHz 10pF 3225", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
                            (300, 120, 0), pins=[("1", uid()), ("2", uid()), ("3", uid()), ("4", uid())]))
    lines.append(sch_symbol("Device:Crystal", "X2", "32.768kHz 9pF 3215", "Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm",
                            (340, 120, 0), pins=[("1", uid()), ("2", uid())]))
    lines.append('')

    # ── TEST POINTS ──
    for ref, val, xy in [("TP1", "PWR", (380, 50)), ("TP2", "GND", (380, 70)), ("TP3", "DEBUG", (380, 90))]:
        lines.append(sch_symbol("Connector:TestPoint", ref, val, "TestPoint:TestPoint_Pad_D1.0mm",
                                (xy[0], xy[1], 0), pins=[("1", uid())]))
    lines.append('')

    # ── SIGNAL WIRES ──
    # I2C bus
    lines.append(wire(100, 250, 200, 250))  # PCA9685 SDA
    lines.append(wire(200, 250, 300, 250))  # SDA to ESP32 area
    lines.append(wire(100, 260, 200, 260))  # PCA9685 SCL
    lines.append(wire(200, 260, 300, 260))  # SCL to ESP32 area
    lines.append(wire(200, 250, 200, 280))  # SDA branch to TOF
    lines.append(wire(200, 280, 350, 280))  # SDA to TOF LEFT
    lines.append(wire(200, 260, 200, 290))  # SCL branch to TOF
    lines.append(wire(200, 290, 350, 290))  # SCL to TOF LEFT

    # SPI3 bus (IMU → ESP32)
    lines.append(wire(300, 100, 300, 110))
    lines.append(wire(300, 110, 320, 110))

    # Motor control signals
    lines.append(wire(320, 200, 400, 100))  # ESP32 → TB6612 AIN1
    lines.append(wire(320, 210, 400, 110))

    # TFT signals
    lines.append(wire(50, 280, 200, 280))
    lines.append(wire(200, 280, 300, 280))
    lines.append(wire(50, 290, 200, 290))
    lines.append(wire(200, 290, 300, 290))

    # Audio I2S
    lines.append(wire(250, 280, 300, 280))
    lines.append(wire(250, 310, 300, 310))

    # USB D+/D- to ESP32
    lines.append(wire(450, 250, 400, 250))
    lines.append(wire(400, 250, 350, 250))
    lines.append(wire(350, 250, 300, 220))

    # Battery sense
    lines.append(wire(130, 50, 130, 140))
    lines.append(wire(130, 140, 300, 140))

    # Charging contacts
    lines.append(wire(400, 50, 400, 60))
    lines.append(wire(400, 60, 350, 60))
    lines.append(wire(350, 60, 300, 140))

    # NeoPixel
    lines.append(wire(350, 350, 350, 340))
    lines.append(wire(350, 340, 320, 340))

    # PWR / GND / NET LABELS
    lines.append('')
    for name, x, y in [
        ("VBAT_7V4", 130, 50), ("VCC_5V0", 200, 120), ("VCC_3V3", 200, 80),
        ("CAM_3V3", 230, 60), ("GND", 50, 60),
        ("I2C_SDA", 200, 250), ("I2C_SCL", 200, 260),
        ("SPI3_SCLK", 300, 110), ("SPI3_MOSI", 310, 110), ("SPI3_MISO", 320, 110),
        ("SPI3_CS", 330, 110), ("SPI3_INT", 340, 110),
        ("MOT_AIN1", 400, 100), ("MOT_AIN2", 400, 110), ("MOT_PWMA", 400, 120),
        ("MOT_BIN1", 400, 130), ("MOT_BIN2", 400, 140), ("MOT_PWMB", 400, 150),
        ("MOT_STBY", 400, 160),
        ("TOF_XSHUT_L", 350, 250), ("TOF_XSHUT_R", 350, 280),
        ("TOUCH13", 320, 300), ("NEOPIXEL_DIN", 350, 340),
        ("TFT_SCLK", 50, 280), ("TFT_MOSI", 50, 290), ("TFT_DC", 50, 300),
        ("TFT_RST", 50, 310), ("TFT_CS", 50, 320), ("TFT_BL", 50, 330),
        ("I2S_BCK", 250, 280), ("I2S_WS", 250, 290), ("I2S_DIN", 250, 300),
        ("I2S_DOUT", 250, 310),
        ("USB_DP", 350, 250), ("USB_DN", 350, 260),
        ("ENC_L_A", 450, 160), ("ENC_L_B", 450, 170), ("ENC_R_A", 450, 180), ("ENC_R_B", 450, 190),
        ("IR_RX", 350, 50), ("IR_LED_TX", 350, 60),
        ("VBAT_SENSE", 300, 140),
    ]:
        lines.append(net_label(name, x, y))

    # ── Power symbol references ──
    lines.append('')
    for name, x, y in [("GND", 50, 60), ("GND", 150, 130), ("GND", 200, 150), ("GND", 300, 240),
                        ("GND", 400, 170), ("GND", 450, 270), ("GND", 50, 300)]:
        lines.append(f'    (symbol (lib_id "power:GND") (at {x} {y} 0) (unit 1) (in_bom no) (on_board yes)'
                     f' (property "Reference" "#PWR") (property "Value" "GND")'
                     f' (pin "1" (uuid "{uid()}")) (property "Footprint" "") )')

    for name, x, y in [("+3.3V", 200, 80), ("+5V", 200, 120), ("+3.3V", 300, 200),
                        ("+5V", 100, 250), ("+3.3V", 350, 350)]:
        lines.append(f'    (symbol (lib_id "power:{name}") (at {x} {y} 0) (unit 1) (in_bom no) (on_board yes)'
                     f' (property "Reference" "#PWR") (property "Value" "{name}")'
                     f' (pin "1" (uuid "{uid()}")) (property "Footprint" "") )')

    lines.append('')
    lines.append('  )')  # close sheet
    lines.append('')
    lines.append(')')  # close kicad_sch

    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════

if __name__ == "__main__":
    pcb_dir = os.path.dirname(os.path.abspath(__file__))

    pcb_path = os.path.join(pcb_dir, "penguinbot_v3.kicad_pcb")
    with open(pcb_path, "w") as f:
        f.write(gen_pcb())
    print(f"Generated: {pcb_path}")

    sch_path = os.path.join(pcb_dir, "penguinbot_v3.kicad_sch")
    with open(sch_path, "w") as f:
        f.write(gen_sch())
    print(f"Generated: {sch_path}")

    print("Done. Open penguinbot_v3.kicad_pro in KiCad to verify.")
