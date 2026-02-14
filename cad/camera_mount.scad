// Pawncamp camera mount - adjustable bracket for OV5647 / Pi Camera Module
// Print in PETG or ASA. 3 walls, 40% infill.
//
// Two-piece: base plate clips onto enclosure lid or screws to wall,
// tilt arm holds the camera PCB and pivots for angle adjustment.

/* [Camera PCB] */
// OV5647 clone board dimensions
cam_w = 25;      // board width
cam_d = 24;      // board depth
cam_thick = 1.2; // PCB thickness
// M2 mounting holes, center-to-center
cam_hole_spacing_x = 21;
cam_hole_spacing_y = 12.5;
cam_hole_d = 2.2; // M2 clearance

/* [Mount] */
wall = 2;
base_w = cam_w + wall * 2 + 4;
base_d = 30;
base_h = 3;

arm_length = 40;  // distance from pivot to camera
arm_w = 10;
arm_h = 4;

pivot_d = 6;       // pivot bolt hole (M5)
pivot_boss_d = 12;

// Lens hole in the camera cradle
lens_d = 10;

// Tilt angle (for preview only - physical angle set by pivot)
tilt_angle = 30;

module base_plate() {
    difference() {
        union() {
            // Flat base
            cube([base_w, base_d, base_h]);

            // Pivot bosses
            for (side = [0, 1]) {
                translate([side * (base_w - arm_w), base_d - pivot_boss_d/2, base_h])
                    cylinder(h=arm_h + 1, d=pivot_boss_d, $fn=30);
            }
        }

        // Mounting holes for base (M3, to attach to enclosure lid or wall)
        for (x = [base_w * 0.25, base_w * 0.75])
            for (y = [base_d * 0.25, base_d * 0.6])
                translate([x, y, -1])
                    cylinder(h=base_h + 2, d=3.2, $fn=20);

        // Pivot holes
        for (side = [0, 1])
            translate([side * (base_w - arm_w), base_d - pivot_boss_d/2, -1])
                cylinder(h=base_h + arm_h + 10, d=pivot_d, $fn=20);
    }
}

module tilt_arm() {
    difference() {
        union() {
            // Two arms
            for (side = [0, 1]) {
                translate([side * (base_w - arm_w), 0, 0]) {
                    hull() {
                        // Pivot end
                        cylinder(h=arm_h, d=pivot_boss_d, $fn=30);
                        // Camera end
                        translate([0, -arm_length, 0])
                            cylinder(h=arm_h, d=pivot_boss_d, $fn=30);
                    }
                }
            }

            // Camera cradle cross-bar
            translate([0, -arm_length - pivot_boss_d/2, 0])
                cube([base_w - arm_w, pivot_boss_d, arm_h]);

            // Camera PCB retaining walls
            cradle_x = (base_w - arm_w)/2 - cam_w/2;
            translate([cradle_x, -arm_length - pivot_boss_d/2 - cam_d - wall, 0]) {
                // Bottom wall
                cube([cam_w + wall*2, wall, arm_h + cam_thick + wall]);
                // Left wall
                cube([wall, cam_d + wall*2, arm_h + cam_thick + wall]);
                // Right wall
                translate([cam_w + wall, 0, 0])
                    cube([wall, cam_d + wall*2, arm_h + cam_thick + wall]);
                // PCB shelf
                translate([wall, wall, 0])
                    cube([cam_w, cam_d, arm_h]);
            }
        }

        // Pivot holes
        for (side = [0, 1])
            translate([side * (base_w - arm_w), 0, -1])
                cylinder(h=arm_h + 2, d=pivot_d, $fn=20);

        // Camera mounting holes (M2)
        cradle_x = (base_w - arm_w)/2 - cam_w/2 + wall;
        cradle_y = -arm_length - pivot_boss_d/2 - wall;
        cam_cx = cradle_x + cam_w/2;
        cam_cy = cradle_y - cam_d/2;
        for (dx = [-1, 1], dy = [-1, 1])
            translate([cam_cx + dx * cam_hole_spacing_x/2,
                       cam_cy + dy * cam_hole_spacing_y/2, -1])
                cylinder(h=arm_h + cam_thick + wall + 2, d=cam_hole_d, $fn=15);

        // Lens hole
        translate([cam_cx, cam_cy, -1])
            cylinder(h=arm_h + 2, d=lens_d, $fn=30);
    }
}

/* [Print Layout] */
assembled = false;

if (assembled) {
    base_plate();
    translate([0, base_d - pivot_boss_d/2, base_h + 0.5])
        rotate([0, 0, 0])
            tilt_arm();
} else {
    base_plate();
    translate([base_w + 15, arm_length + pivot_boss_d, 0])
        tilt_arm();
}
