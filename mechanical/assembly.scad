// PenguinBot V3 — Full Assembly Preview
// V3: Compact body, TOF sensors, camera, charging dock
include <config.scad>
include <body.scad>
include <head.scad>
include <leg.scad>
include <wheel.scad>
include <dock.scad>

module penguinbot_assembly() {
    robot_base_z = WHEEL_DIAMETER/2 + LEG_LOWER_L + LEG_UPPER_L;

    // === Body ===
    translate([0, 0, robot_base_z + 15])
        body_assembly();

    // === Head ===
    translate([0, 0, robot_base_z + BODY_H + HEAD_DIAMETER/2 - 5]) {
        color("White") head_front();
        color("WhiteSmoke") head_back();
    }

    // === Legs ===
    for (side = [-1, 1]) {
        leg_x = side * (BODY_W/2 + 10);

        // Hip bracket
        translate([side * (BODY_W/2 + 5), 0,
                   robot_base_z + 5])
            color("DimGray") hip_bracket(side);

        // Hip servo
        translate([leg_x, 0, robot_base_z + 5])
            rotate([0, 90, 0])
            color("Blue")
                cube([SERVO_BODY_W, SERVO_BODY_H, SERVO_BODY_D], center=true);

        // Upper leg
        translate([leg_x, 0, robot_base_z + LEG_UPPER_L/2])
            color("Gray")
            leg_upper(side);

        // Knee servo
        translate([leg_x, 0, WHEEL_DIAMETER/2 + LEG_LOWER_L + 5])
            rotate([0, 90, 0])
            color("Blue")
                cube([SERVO_BODY_W, SERVO_BODY_H, SERVO_BODY_D], center=true);

        // Lower leg
        translate([leg_x, 0, WHEEL_DIAMETER/2 + LEG_LOWER_L/2])
            color("Gray")
            leg_lower(side);

        // Wheel assembly
        translate([leg_x, 0, WHEEL_DIAMETER/4])
            wheel_assembly();
    }

    // === Display ===
    translate([0, 0, robot_base_z + BODY_H + HEAD_DIAMETER/2])
        color("#222")
            cube([TFT_DISPLAY_W, TFT_DISPLAY_H, TFT_DISPLAY_T], center=true);

    // === V3: TOF sensors (front, downward 45°) ===
    for (x = [-TOF_SPACING/2, TOF_SPACING/2])
        translate([x, BODY_D/2 - TOF_OFFSET_Y, robot_base_z + TOF_MOUNT_Z])
            rotate([TOF_TILT_ANGLE, 0, 0])
            color("#4caf50")
                cube([4.4, 2.4, 1.0], center=true);

    // === V3: Camera lens (head top) ===
    translate([0, HEAD_DIAMETER/2 - 8, robot_base_z + BODY_H + CAM_HOLE_Z])
        rotate([90, 0, 0])
        color("#333")
            cylinder(d=CAM_HOLE_D, h=15, center=true, $fn=24);

    // === V3: Charging contacts (body bottom center) ===
    for (x = [-DOCK_CONTACT_SPACING/2, DOCK_CONTACT_SPACING/2])
        translate([x, BODY_D/2 + 1, robot_base_z + WALL_THICKNESS + 4])
            rotate([90, 0, 0])
            color("Gold")
                cylinder(d=DOCK_CONTACT_D, h=3, center=true, $fn=24);

    // === V3: Charging Dock (offset for visibility) ===
    translate([0, -BODY_D - 20, 0])
        dock_assembly();

    // === Ground reference ===
    %translate([0, 0, -WHEEL_DIAMETER/2 - 2])
        cube([160, 160, 1], center=true);
}

// Preview full assembly
penguinbot_assembly();

// ===== V3 Dimension Reference =====
echo("===== PenguinBot V3 Dimension Summary =====");
echo("Total Height:", ROBOT_TOTAL_H, "mm (V2: 155mm)");
echo("Total Width:", BODY_W + 30, "mm");
echo("Total Depth:", BODY_D, "mm");
echo("Wheel Diameter:", WHEEL_DIAMETER, "mm");
echo("PCB:", PCB_W, "x", PCB_D, "x", PCB_T, "mm");
echo("TOF Spacing:", TOF_SPACING, "mm, Tilt:", TOF_TILT_ANGLE, "deg");
echo("Camera Hole:", CAM_HOLE_D, "mm");
echo("Dock:", DOCK_BASE_W, "x", DOCK_BASE_D, "mm");
echo("Estimated CoG Height:", WHEEL_DIAMETER/2 + LEG_LOWER_L + LEG_UPPER_L + BODY_H*0.35, "mm");
