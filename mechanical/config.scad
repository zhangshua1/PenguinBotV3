// PenguinBot V3 — Print Configuration & Shared Utilities
// Units: mm | Tolerance for 3D printed parts
// V3: Compact body, custom PCB, TOF sensors, camera, charging dock

// ===== Print Parameters =====
LAYER_HEIGHT = 0.12;  // Appearance parts
WALL_THICKNESS = 1.6; // 3 perimeters @ 0.4mm nozzle → 1.2mm, add safety margin
CLEARANCE = 0.15;     // Hole compensation for FDM
TIGHT_FIT = 0.05;     // Press-fit tolerance
SLIP_FIT = 0.25;      // Sliding fit tolerance

// ===== MG90S Servo Dimensions =====
SERVO_BODY_W = 22.8;
SERVO_BODY_H = 12.2;
SERVO_BODY_D = 29.5;
SERVO_FLANGE_W = 32.2;
SERVO_FLANGE_H = 2.0;
SERVO_MOUNT_HOLE_SPACING = 27.0;
SERVO_MOUNT_HOLE_D = 2.0 + CLEARANCE;
SERVO_SPLINE_D = 4.8;
SERVO_SPLINE_OFFSET = 10.0;  // Spline center from top edge

// ===== N20 Motor Dimensions =====
N20_BODY_D = 24.4;
N20_BODY_L = 13.0;
N20_GEARBOX_D = 24.4;
N20_GEARBOX_L = 12.0;
N20_SHAFT_D = 3.0;
N20_SHAFT_L = 12.0;
N20_MOUNT_HOLE_SPACING = 17.0;
N20_MOUNT_HOLE_D = 2.5;

// ===== AS5600 Encoder =====
AS5600_PCB_W = 16.0;
AS5600_PCB_H = 12.7;
AS5600_PCB_T = 1.6;
MAGNET_D = 6.0;
MAGNET_H = 2.0;

// ===== Display =====
TFT_DISPLAY_W = 31.5;
TFT_DISPLAY_H = 43.5;
TFT_DISPLAY_T = 2.5;
TFT_ACTIVE_W = 24.0;
TFT_ACTIVE_H = 32.0;
TFT_PCB_W = 36.0;
TFT_PCB_H = 52.0;

// ===== Battery 2S 1500mAh (typical) =====
BATTERY_W = 35.0;
BATTERY_H = 18.0;
BATTERY_D = 70.0;

// ===== V3: Custom PCB Dimensions =====
PCB_W = 56.0;
PCB_D = 38.0;
PCB_T = 1.6;
PCB_MOUNT_HOLE_SPACING_X = 48.0;  // M2 mount holes
PCB_MOUNT_HOLE_SPACING_Y = 30.0;
PCB_MOUNT_Z = 22.0;               // PCB height from body bottom

// ===== V3: ESP32-S3 Module on PCB =====
ESP32_MODULE_W = 25.5;
ESP32_MODULE_D = 18.0;
ESP32_MODULE_H = 3.1;
ESP32_ANTENNA_EXTEND = 5.0;  // Antenna extends beyond PCB edge

// ===== V3: General Dimensions (compact redesign) =====
BODY_W = 48.0;      // V2: 60.0 (-20%)
BODY_D = 42.0;      // V2: 45.0 (-7%)
BODY_H = 48.0;      // V2: 55.0 (-13%)
HEAD_DIAMETER = 55.0; // Maintain visual proportion
HEAD_H = 40.0;
LEG_UPPER_L = 28.0;
LEG_LOWER_L = 32.0;
WHEEL_DIAMETER = 45.0;
WHEEL_WIDTH = 12.0;
ROBOT_TOTAL_H = 142.0; // V2: 155.0 (-8%)

// ===== V3: TOF Sensor Mount =====
TOF_WINDOW_W = 6.0;     // TX/RX window
TOF_WINDOW_H = 3.0;
TOF_TILT_ANGLE = 45;    // Downward tilt from horizontal
TOF_SPACING = 28.0;     // Center-to-center between L/R sensors
TOF_MOUNT_Z = 8.0;      // Height above body floor
TOF_OFFSET_Y = 15.0;    // Forward offset from body center

// ===== V3: Camera =====
CAM_HOLE_D = 6.5;       // M6 threaded lens barrel
CAM_HOLE_Z = 12.0;      // Distance from head top

// ===== V3: Touch Electrode =====
TOUCH_GROOVE_D = 14.0;  // Touch-sensitive area diameter
TOUCH_GROOVE_DEPTH = 0.6;
TOUCH_GROOVE_Z = 18.0;  // Position on head

// ===== V3: Charging Dock =====
DOCK_CONTACT_SPACING = 18.0;   // Pogo pin pair spacing
DOCK_CONTACT_D = 6.0;          // Contact pad diameter
DOCK_CONTACT_Z = -2.0;         // Protrudes 2mm below bottom cover

// ===== V3: Charging Dock Station =====
DOCK_BASE_W = 70.0;
DOCK_BASE_D = 60.0;
DOCK_BASE_H = 3.0;
DOCK_GUIDE_ANGLE = 30;         // Guide rail opening angle
DOCK_GUIDE_L = 40.0;           // Guide rail length
DOCK_GUIDE_H = 10.0;           // Guide rail height
DOCK_POGO_X = 10.0;            // Pogo pin x-offset from center
DOCK_POGO_Z = 8.0;             // Pogo pin height
DOCK_IR_WINDOW_W = 8.0;
DOCK_IR_WINDOW_H = 6.0;

// M2 / M3 fastener clearances
M2_CLEAR = 2.2;
M2_TAP = 1.6;
M2_NUT_D = 4.5;
M2_NUT_H = 1.8;
M3_CLEAR = 3.3;
M3_TAP = 2.5;

// ===== Utility Modules =====
module servo_cutout() {
    // Main body
    translate([0, 0, -SERVO_BODY_D/2])
        cube([SERVO_BODY_W + SLIP_FIT, SERVO_BODY_H + SLIP_FIT, SERVO_BODY_D + 1], center=true);
    // Flange
    translate([0, 0, -SERVO_FLANGE_H/2])
        cube([SERVO_FLANGE_W + SLIP_FIT, SERVO_FLANGE_H + SLIP_FIT, SERVO_BODY_D], center=true);
    // Mounting holes
    for (x = [-1, 1])
        translate([x * SERVO_MOUNT_HOLE_SPACING/2, 0, -SERVO_BODY_D/2])
            cylinder(d=SERVO_MOUNT_HOLE_D, h=SERVO_BODY_D + 2, center=true, $fn=16);
}

module n20_cutout() {
    union() {
        // Motor body
        cylinder(d=N20_BODY_D + SLIP_FIT, h=N20_BODY_L + 1, center=true, $fn=32);
        // Gearbox
        translate([0, 0, N20_BODY_L/2 + N20_GEARBOX_L/2])
            cylinder(d=N20_GEARBOX_D + SLIP_FIT, h=N20_GEARBOX_L + 0.5, center=true, $fn=32);
        // Mount holes
        for (x = [-1, 1])
            translate([x * N20_MOUNT_HOLE_SPACING/2, 0, 0])
                cylinder(d=N20_MOUNT_HOLE_D + CLEARANCE, h=30, center=true, $fn=16);
    }
}

// V3: PCB mounting boss module
module pcb_mount_boss(h=6) {
    difference() {
        cylinder(d=5, h=h, $fn=16);
        cylinder(d=M2_TAP, h=h + 2, $fn=16);
    }
}

// V3: TOF window cutout (angled)
module tof_window_cutout() {
    rotate([TOF_TILT_ANGLE, 0, 0])
        cube([TOF_WINDOW_W, TOF_WINDOW_H + 1, 8], center=true);
}

// counterbore for M2 flat head screw
module m2_counterbore(length=10) {
    union() {
        cylinder(d=M2_CLEAR, h=length, center=false, $fn=16);
        translate([0, 0, length - 2.5])
            cylinder(d=4.5, h=3, center=false, $fn=16);
    }
}

// Hex nut trap (horizontal)
module m2_nut_trap() {
    cylinder(d=M2_NUT_D + 0.15, h=M2_NUT_H + 0.1, $fn=6);
}
