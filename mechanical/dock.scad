// PenguinBot V3 — Charging Dock Station
// Guide rails, pogo pin contacts, IR beacon window
include <config.scad>

// ===== Dock Base Plate =====
module dock_base() {
    difference() {
        union() {
            // Main platform
            translate([0, 0, DOCK_BASE_H/2])
                cube([DOCK_BASE_W, DOCK_BASE_D, DOCK_BASE_H], center=true);

            // Rear wall (stop)
            translate([0, DOCK_BASE_D/2 - 5, DOCK_GUIDE_H/2 + DOCK_BASE_H])
                cube([DOCK_BASE_W, 5, DOCK_GUIDE_H], center=true);

            // Pogo pin tower (center rear)
            translate([0, DOCK_BASE_D/2 - 12, DOCK_POGO_Z/2 + DOCK_BASE_H])
                cube([DOCK_CONTACT_SPACING + 16, 12, DOCK_POGO_Z], center=true);

            // Left guide rail
            translate([-DOCK_BASE_W/4, 0, DOCK_GUIDE_H/2 + DOCK_BASE_H])
                rotate([0, 0, DOCK_GUIDE_ANGLE])
                cube([DOCK_GUIDE_L, 3, DOCK_GUIDE_H], center=true);

            // Right guide rail
            translate([DOCK_BASE_W/4, 0, DOCK_GUIDE_H/2 + DOCK_BASE_H])
                rotate([0, 0, -DOCK_GUIDE_ANGLE])
                cube([DOCK_GUIDE_L, 3, DOCK_GUIDE_H], center=true);

            // Entry ramp (front, beveled)
            translate([0, -DOCK_BASE_D/2 + 4, 1.5])
                rotate([-5, 0, 0])
                cube([DOCK_BASE_W - 8, 10, 2], center=true);
        }

        // Pogo pin holes (M3 clearance for spring pins)
        for (x = [-DOCK_POGO_X, DOCK_POGO_X])
            translate([x, DOCK_BASE_D/2 - 8, DOCK_BASE_H - 1])
                cylinder(d=M3_CLEAR, h=DOCK_POGO_Z + 4, $fn=16);

        // IR LED window (between pogo pins)
        translate([0, DOCK_BASE_D/2 - 8, DOCK_BASE_H + DOCK_POGO_Z/2])
            cube([DOCK_IR_WINDOW_W, 6, DOCK_IR_WINDOW_H], center=true);

        // Cable exit (rear)
        translate([0, DOCK_BASE_D/2 - 1, DOCK_BASE_H - 1])
            cube([12, 6, 5], center=true);

        // Anti-slip pad recesses (4 corners, 1mm deep)
        for (x = [-DOCK_BASE_W/2 + 8, DOCK_BASE_W/2 - 8])
            for (y = [-DOCK_BASE_D/2 + 8, DOCK_BASE_D/2 - 8])
                translate([x, y, 0.5])
                    cylinder(d=12, h=2, center=true, $fn=24);

        // Screw access holes for wall mount (optional)
        for (x = [-DOCK_BASE_W/2 + 10, DOCK_BASE_W/2 - 10])
            translate([x, 0, 0])
                cylinder(d=M3_CLEAR + 1, h=DOCK_BASE_H + 2, center=true, $fn=16);
    }
}

// ===== Dock Cover / Faceplate =====
module dock_faceplate() {
    difference() {
        union() {
            // Faceplate body
            translate([0, 0, 2])
                cube([DOCK_BASE_W, 16, 5], center=true);

            // Rounded top
            translate([0, -3, 5])
                rotate([0, 90, 0])
                cylinder(d=10, h=DOCK_BASE_W, center=true, $fn=32);
        }

        // Pogo pin pass-through
        for (x = [-DOCK_POGO_X, DOCK_POGO_X])
            translate([x, 0, DOCK_BASE_H + 1])
                cylinder(d=DOCK_CONTACT_D + 0.5, h=10, $fn=24);

        // IR window cutout
        translate([0, 0, DOCK_BASE_H + DOCK_POGO_Z/2 + 1])
            cube([DOCK_IR_WINDOW_W + 1, 4, DOCK_IR_WINDOW_H + 1], center=true);

        // Mounting holes to base
        for (x = [-DOCK_BASE_W/2 + 10, DOCK_BASE_W/2 - 10])
            translate([x, -4, 3])
                rotate([90, 0, 0])
                cylinder(d=M2_CLEAR, h=8, center=true, $fn=16);
    }
}

// ===== IR LED Holder =====
module ir_led_holder() {
    difference() {
        union() {
            // Body
            cylinder(d=10, h=8, $fn=24);
            // Mount flange
            translate([0, 0, 7])
                cylinder(d=14, h=2, $fn=24);
        }
        // LED cavity (5mm IR LED)
        translate([0, 0, -1])
            cylinder(d=5.2, h=8, $fn=20);
        // Wire channel
        translate([0, 0, -1])
            cylinder(d=3, h=12, center=true, $fn=12);
    }
}

// ===== Full Dock Assembly =====
module dock_assembly() {
    color("DimGray") dock_base();
    color("#333") dock_faceplate();

    // Pogo pins (simplified representation)
    for (x = [-DOCK_POGO_X, DOCK_POGO_X])
        translate([x, DOCK_BASE_D/2 - 8, DOCK_BASE_H + DOCK_POGO_Z/2])
            rotate([90, 0, 0])
            color("Gold")
                cylinder(d=3, h=14, center=true, $fn=16);

    // IR LED
    translate([0, DOCK_BASE_D/2 - 11, DOCK_BASE_H + DOCK_POGO_Z/2 + 2])
        rotate([90, 0, 0])
        color("White")
            cylinder(d=5, h=8, center=true, $fn=20);
}

// Preview
dock_base();
// dock_faceplate();
// ir_led_holder();
// dock_assembly();
