// Pawncamp enclosure - Pi 5 + relay module
// Print in PETG or ASA. 3 walls, 30% infill.
//
// Two-piece snap-fit box. Bottom holds the Pi 5 and relay module
// side by side. Lid snaps on with clip tabs.

/* [Dimensions] */
// Wall thickness
wall = 2.5;
// Internal padding around components
pad = 3;
// Snap-fit clip depth
clip_depth = 1.2;

/* [Pi 5 Board] */
pi_w = 85;    // width
pi_d = 56;    // depth
pi_h = 20;    // height including tallest connector (USB-A)

/* [Relay Module] */
relay_w = 50;
relay_d = 26;
relay_h = 20;

/* [Standoff] */
standoff_h = 4;      // height of PCB standoffs
standoff_d = 6;      // standoff outer diameter
standoff_hole = 2.2; // M2 screw hole (for Pi mounting)
// Pi 5 mounting holes: 58mm x 49mm pattern, 3.5mm from edges
pi_hole_x = 58;
pi_hole_y = 49;

/* [Ventilation] */
vent_slot_w = 2;
vent_slot_gap = 3;
vent_count = 8;

/* [Cable Cutouts] */
usbc_w = 12;   // USB-C power cutout width
usbc_h = 8;    // USB-C power cutout height
barrel_d = 8;  // 2.1mm barrel jack hole diameter
ribbon_w = 18; // camera ribbon cable slot width
ribbon_h = 3;

// Computed internals
inner_w = pi_w + pad + relay_w + pad * 2;
inner_d = max(pi_d, relay_d) + pad * 2;
inner_h = max(pi_h, relay_h) + standoff_h + pad;

outer_w = inner_w + wall * 2;
outer_d = inner_d + wall * 2;
outer_h = inner_h + wall;

lid_h = wall + 3; // lid wall height for overlap

module rounded_box(w, d, h, r=3) {
    hull() {
        for (x = [r, w-r], y = [r, d-r])
            translate([x, y, 0])
                cylinder(h=h, r=r, $fn=30);
    }
}

module standoff(x, y) {
    translate([x, y, wall]) {
        difference() {
            cylinder(h=standoff_h, d=standoff_d, $fn=20);
            cylinder(h=standoff_h+1, d=standoff_hole, $fn=20);
        }
    }
}

module bottom() {
    difference() {
        // Outer shell
        rounded_box(outer_w, outer_d, outer_h);

        // Hollow interior
        translate([wall, wall, wall])
            rounded_box(inner_w, inner_d, inner_h + 1, r=2);

        // USB-C cutout (Pi left side)
        translate([wall + pad + 11.2 - usbc_w/2, -1, wall + standoff_h + 2])
            cube([usbc_w, wall + 2, usbc_h]);

        // 12V barrel jack hole (right side, relay area)
        translate([outer_w - wall - pad - relay_w/2, -1, wall + standoff_h + relay_h/2])
            rotate([-90, 0, 0])
                cylinder(h=wall+2, d=barrel_d, $fn=20);

        // Camera ribbon cable slot (back wall)
        translate([wall + pad + pi_w/2 - ribbon_w/2, outer_d - wall - 1, wall + standoff_h])
            cube([ribbon_w, wall + 2, ribbon_h]);

        // Solenoid wire hole (back wall, relay side)
        translate([wall + pad*2 + pi_w + relay_w/2, outer_d - wall - 1, wall + standoff_h + relay_h/2])
            rotate([-90, 0, 0])
                cylinder(h=wall+2, d=6, $fn=20);

        // Ventilation slots (bottom)
        vent_start = outer_w/2 - (vent_count * (vent_slot_w + vent_slot_gap))/2;
        for (i = [0:vent_count-1])
            translate([vent_start + i * (vent_slot_w + vent_slot_gap), outer_d/4, -1])
                cube([vent_slot_w, outer_d/2, wall + 2]);
    }

    // Pi 5 standoffs
    pi_origin_x = wall + pad;
    pi_origin_y = wall + pad;
    // Pi 5 holes are 3.5mm from board edges
    pi_hx = 3.5;
    pi_hy = 3.5;
    standoff(pi_origin_x + pi_hx, pi_origin_y + pi_hy);
    standoff(pi_origin_x + pi_hx + pi_hole_x, pi_origin_y + pi_hy);
    standoff(pi_origin_x + pi_hx, pi_origin_y + pi_hy + pi_hole_y);
    standoff(pi_origin_x + pi_hx + pi_hole_x, pi_origin_y + pi_hy + pi_hole_y);

    // Clip receptacles on outer walls (for lid)
    for (y = [outer_d * 0.25, outer_d * 0.75]) {
        // Left wall
        translate([0, y - 3, outer_h - 4])
            cube([wall + clip_depth, 6, 3]);
        // Right wall
        translate([outer_w - wall - clip_depth, y - 3, outer_h - 4])
            cube([wall + clip_depth, 6, 3]);
    }

    // Mounting tabs
    tab_w = 15;
    tab_d = 12;
    tab_hole = 4;
    for (x = [outer_w * 0.2, outer_w * 0.8]) {
        translate([x - tab_w/2, -tab_d + wall, 0]) {
            difference() {
                cube([tab_w, tab_d, wall]);
                translate([tab_w/2, tab_d/2, -1])
                    cylinder(h=wall+2, d=tab_hole, $fn=20);
            }
        }
    }
}

module lid() {
    lip = 1.5; // inset lip overlap

    difference() {
        union() {
            // Flat top
            rounded_box(outer_w, outer_d, wall);

            // Inset lip
            translate([wall + lip/2, wall + lip/2, wall])
                rounded_box(inner_w - lip, inner_d - lip, lid_h, r=1.5);
        }

        // Ventilation slots on lid
        vent_start = outer_w/2 - (vent_count * (vent_slot_w + vent_slot_gap))/2;
        for (i = [0:vent_count-1])
            translate([vent_start + i * (vent_slot_w + vent_slot_gap), outer_d/4, -1])
                cube([vent_slot_w, outer_d/2, wall + 2]);
    }

    // Snap clips
    for (y = [outer_d * 0.25, outer_d * 0.75]) {
        // Left
        translate([wall, y - 2.5, wall + lid_h - 3]) {
            hull() {
                cube([clip_depth, 5, 2]);
                translate([clip_depth, 0, 2])
                    cube([0.5, 5, 1]);
            }
        }
        // Right
        translate([outer_w - wall - clip_depth, y - 2.5, wall + lid_h - 3]) {
            hull() {
                cube([clip_depth, 5, 2]);
                translate([-0.5, 0, 2])
                    cube([0.5, 5, 1]);
            }
        }
    }
}

/* [Print Layout] */
// Set to true to show assembled, false for print layout
assembled = false;

if (assembled) {
    bottom();
    translate([0, 0, outer_h + lid_h + wall])
        rotate([180, 0, 0])
            lid();
} else {
    bottom();
    translate([outer_w + 10, 0, 0])
        lid();
}
