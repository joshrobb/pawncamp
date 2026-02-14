// Pawncamp nozzle mount - adjustable tube clamp with pivot
// Print in PETG or ASA. 3 walls, 40% infill.
//
// Clamps onto 13mm poly irrigation tube with a hinged jaw
// and M3 bolt. Base screws to wall or shelf near the food bowl.

/* [Tube] */
tube_od = 13;     // 13mm poly irrigation tube outer diameter
clamp_gap = 1.0;  // clearance around tube

/* [Mount] */
wall = 3;
base_w = 35;
base_d = 30;
base_h = 4;

// Pivot bolt (M4)
pivot_d = 4.2;
pivot_boss_d = 10;

// Clamp bolt (M3)
clamp_bolt_d = 3.2;
clamp_nut_w = 5.7;  // M3 nut width across flats

tube_r = (tube_od + clamp_gap) / 2;
clamp_h = 20;        // height of the clamp jaws

/* [Ball Joint Angles] */
// For preview - actual angle is set by pivot friction
angle_x = 15;
angle_z = 0;

module base() {
    difference() {
        union() {
            // Flat base plate
            cube([base_w, base_d, base_h]);

            // Pivot boss rising from base
            translate([base_w/2, base_d/2, base_h])
                cylinder(h=pivot_boss_d/2 + wall, d=pivot_boss_d + wall*2, $fn=30);
        }

        // Mounting holes (M4 countersunk)
        for (x = [8, base_w - 8])
            for (y = [8, base_d - 8])
                translate([x, y, -1]) {
                    cylinder(h=base_h + 2, d=4.2, $fn=20);
                    // Countersink
                    translate([0, 0, base_h - 1.5])
                        cylinder(h=3, d1=4.2, d2=8, $fn=20);
                }

        // Pivot hole through boss
        translate([base_w/2, base_d/2, base_h - 1])
            cylinder(h=pivot_boss_d + wall + 2, d=pivot_d, $fn=20);
    }
}

module clamp_half(is_left=true) {
    total_w = tube_r + wall + 5; // half-clamp width

    difference() {
        union() {
            // Main jaw body
            translate([0, 0, 0])
                cube([total_w, clamp_h, tube_r + wall]);

            // Semicircular tube channel top
            translate([0, clamp_h/2, tube_r + wall])
                rotate([0, 90, 0])
                    cylinder(h=total_w, r=tube_r + wall, $fn=40);

            // Bolt ear
            translate([total_w - 1, clamp_h/2, tube_r + wall])
                cube([8, clamp_h * 0.3, wall], center=true);
        }

        // Tube channel (semicircle)
        translate([-1, clamp_h/2, tube_r + wall])
            rotate([0, 90, 0])
                cylinder(h=total_w + 2, r=tube_r, $fn=40);

        // Cut away the wrong half of the tube channel
        if (is_left) {
            translate([-1, clamp_h/2, -1])
                cube([total_w + 10, clamp_h, tube_r + wall + tube_r + wall + 2]);
        } else {
            translate([-1, -clamp_h/2, -1])
                cube([total_w + 10, clamp_h, tube_r + wall + tube_r + wall + 2]);
        }

        // Bolt hole through ear
        translate([total_w + 2, clamp_h/2, tube_r + wall])
            rotate([0, -90, 0])
                cylinder(h=10, d=clamp_bolt_d, $fn=20);

        // Nut trap (on one half only)
        if (!is_left) {
            translate([total_w - 5, clamp_h/2, tube_r + wall])
                rotate([0, -90, 0])
                    cylinder(h=3, d=clamp_nut_w / cos(30), $fn=6);
        }
    }

    // Pivot stub (bottom, for connecting to base)
    if (is_left) {
        translate([total_w/2, -2, 0]) {
            difference() {
                cylinder(h=base_h + pivot_boss_d/2 + wall, d=pivot_boss_d, $fn=30);
                translate([0, 0, -1])
                    cylinder(h=base_h + pivot_boss_d + wall + 2, d=pivot_d, $fn=20);
            }
        }
    }
}

module clamp_assembly() {
    // Left half (with pivot stub)
    clamp_half(is_left=true);

    // Right half (mirrored, with nut trap)
    translate([0, 0, (tube_r + wall) * 2])
        mirror([0, 0, 1])
            clamp_half(is_left=false);
}

/* [Print Layout] */
assembled = false;

if (assembled) {
    base();
    translate([base_w/2 - (tube_r + wall + 5)/2, base_d/2 - clamp_h/2,
               base_h + pivot_boss_d/2 + wall])
        rotate([angle_x, 0, angle_z])
            clamp_assembly();
} else {
    base();

    // Print halves flat
    translate([base_w + 10, 0, 0])
        clamp_half(is_left=true);

    translate([base_w + 10 + tube_r + wall + 15, 0, 0])
        clamp_half(is_left=false);
}
