// EcoCell v3 — land enclosure adapter plate
// Fits Hammond 1554H2GY (180x120x60). 3D-print (PETG/ASA) or mill from 2-3mm
// acetal/FR4. Pockets require a printed/milled part; for laser-cut flat stock,
// omit pockets and laminate a second gasket layer for the acoustic path.
// Units: mm. All dimensions parametric — verify insert pattern against the
// actual enclosure before cutting (Hammond insert layout varies by size).

// ---- parameters ----
plate_x      = 160;    // plate length (fits 172 internal with cable clearance)
plate_y      = 100;    // plate width (fits 112 internal with gland clearance)
plate_t      = 3;      // plate thickness
corner_r     = 4;

// enclosure M3 insert pattern (VERIFY against physical part before cutting)
insert_dx    = 148;    // insert spacing X
insert_dy    =  88;    // insert spacing Y
insert_hole  = 3.2;    // M3 clearance

// EcoCell PCBA mounting holes (80x110 board; VERIFY against board drawing)
board_dx     = 104;    // hole spacing along board length
board_dy     =  74;    // hole spacing along board width
board_hole   = 2.7;    // M2.5 clearance
board_off_x  = 10;     // board hole-pattern origin offset from plate corner
board_off_y  = 13;

// acoustic path: cavity under vent + channel to mic position
vent_cav_d   = 12;     // vent cavity diameter (aligns with enclosure P3 vent)
vent_cav_z   = 2.0;    // cavity depth
channel_w    = 5;      // acoustic channel width
channel_z    = 2.0;
// mic position in board coordinates — MK1 location on the PCBA;
// VERIFY against mechanical/ecocell-v3-board.step before cutting.
mic_x        = board_off_x + 30;
mic_y        = board_off_y + 40;
mic_ring_d   = 10;     // foam ring seat diameter
mic_ring_z   = 0.8;    // shallow seat for the foam gasket ring

// battery restraint: strap slots
strap_w      = 4;
strap_len    = 30;

$fn = 64;

module plate_blank() {
  hull()
    for (x = [corner_r, plate_x - corner_r])
      for (y = [corner_r, plate_y - corner_r])
        translate([x, y, 0]) cylinder(r = corner_r, h = plate_t);
}

module holes_xy(dx, dy, d, ox, oy) {
  for (x = [0, dx]) for (y = [0, dy])
    translate([ox + x, oy + y, -1]) cylinder(d = d, h = plate_t + 2);
}

difference() {
  plate_blank();

  // enclosure insert holes, centered
  holes_xy(insert_dx, insert_dy, insert_hole,
           (plate_x - insert_dx) / 2, (plate_y - insert_dy) / 2);

  // board standoff holes
  holes_xy(board_dx, board_dy, board_hole, board_off_x, board_off_y);

  // vent cavity (top face down)
  translate([plate_x/2, plate_y/2, plate_t - vent_cav_z])
    cylinder(d = vent_cav_d, h = vent_cav_z + 0.1);

  // acoustic channel: cavity to mic seat
  hull() {
    translate([plate_x/2, plate_y/2, plate_t - channel_z])
      cylinder(d = channel_w, h = channel_z + 0.1);
    translate([mic_x, mic_y, plate_t - channel_z])
      cylinder(d = channel_w, h = channel_z + 0.1);
  }

  // mic foam-ring seat
  translate([mic_x, mic_y, plate_t - mic_ring_z])
    cylinder(d = mic_ring_d, h = mic_ring_z + 0.1);
  // mic through-hole (sound continues up into PCBA hole)
  translate([mic_x, mic_y, -1]) cylinder(d = 5, h = plate_t + 2);

  // battery strap slots (two pairs, right side of plate)
  for (y = [20, plate_y - 20 - strap_len])
    translate([plate_x - 24, y, -1])
      cube([strap_w, strap_len, plate_t + 2]);
}
