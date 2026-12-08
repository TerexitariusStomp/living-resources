// EcoCell v3 — submersible enclosure end cap
// Machine from acetal (POM-C) disk. Piston-style: inserts into the bore of
// 4" Sch80 PVC pipe (bore 97.2 mm nominal — MEASURE the actual pipe bore and
// adjust cap_d for 0.1–0.3 mm sliding clearance before the grooves).
// Two radial O-ring grooves per ENCLOSURE-WATER-DESIGN §2.
// Units: mm.

// ---- parameters ----
cap_d        = 96.9;   // cap OD = measured bore minus 0.2–0.3 sliding clearance
cap_t        = 20;     // cap thickness
groove_cs    = 3.53;   // O-ring cross-section (FKM 75A)
groove_depth = 3.00;   // radial depth -> 15% squeeze per design doc
groove_width = 4.8;
groove1_z    = 6;      // first groove position from outer face
groove_pitch = 8;      // spacing between the two grooves
chamfer      = 0.8;

// jack holes for extraction (M6 thread, modeled as clearance — tap after)
jack_hole_d  = 5.0;    // M6 tap drill
jack_r       = 30;     // hole circle radius
jack_depth   = 12;

// penetrator holes — set counts to 0 for a plain cap; wet cap B uses these.
// epoxy-potted penetrator construction per design doc §3.
pen_holes    = [10.0, 10.0];   // diameters; [] = none. P1 hydrophone, P2 blank/relay
pen_spacing  = 24;
pen_offset_r = 18;             // radial distance from center

// optional shallow weight-saving dish on inner face (keeps grooves/strength)
dish_d       = 70;
dish_z       = 4;

$fn = 128;

module groove(z) {
  // annular groove into the cylindrical surface at height z
  difference() {
    translate([0, 0, z - groove_width/2])
      cylinder(d = cap_d + 2, h = groove_width);
    translate([0, 0, z - groove_width/2 - 1])
      cylinder(d = cap_d - 2*groove_depth, h = groove_width + 2);
  }
}

module cap_blank() {
  // disk with small chamfers on both rim edges
  hull() {
    cylinder(d = cap_d - 2*chamfer, h = 0.01);
    translate([0, 0, chamfer]) cylinder(d = cap_d, h = 0.01);
  }
  translate([0, 0, chamfer]) cylinder(d = cap_d, h = cap_t - 2*chamfer);
  hull() {
    translate([0, 0, cap_t - chamfer]) cylinder(d = cap_d, h = 0.01);
    translate([0, 0, cap_t - 0.01]) cylinder(d = cap_d - 2*chamfer, h = 0.01);
  }
}

difference() {
  cap_blank();

  groove(groove1_z);
  groove(groove1_z + groove_pitch);

  // extraction jack holes, two opposite
  for (a = [0, 180])
    translate([jack_r*cos(a), jack_r*sin(a), cap_t - jack_depth])
      cylinder(d = jack_hole_d, h = jack_depth + 1);

  // penetrator holes through full thickness
  for (i = [0 : len(pen_holes)-1])
    translate([pen_offset_r, (i - (len(pen_holes)-1)/2) * pen_spacing, -1])
      cylinder(d = pen_holes[i], h = cap_t + 2);

  // inner-face dish (bottom = z0 side)
  translate([0, 0, -0.1]) cylinder(d = dish_d, h = dish_z);
}
