// EcoCell v3 — submersible enclosure internal sled
// Ladder-frame sled sliding inside the 97.2 mm bore of the 4" Sch80 housing.
// Laser-cut from 3 mm acetal/FR4 (flat pattern) or 3D-print solid.
// PCBA mounts on standoffs at the board hole pattern; battery straps beside.
// Units: mm.

// ---- parameters ----
sled_w    = 95.0;   // width: bore 97.2 minus sliding clearance
sled_l    = 280;    // length: housing 300 minus end-cap insertion depths
sled_t    = 3;
rail_w    = 8;      // side rail width
rung_w    = 12;     // cross-rung width
corner_r  = 3;

// board hole pattern — absolute board-coordinate positions verified against
// ecocell-v3.kicad_pcb H1-H4. x runs along the sled length; y is centered
// across the sled width. Pattern is trapezoidal, not a corner rectangle.
board_holes = [[40, 4], [80, 4], [4, 76], [106, 76]];
board_hole = 2.7;
board_off_x = 12;   // board x-origin from sled end
board_center_y = sled_w/2;
board_off_y = board_center_y - 40;  // board y=0 edge; board width is 80

// battery strap slots
strap_w   = 4;
strap_len = 26;
strap_x   = 170;    // battery zone start

// extraction cord hole at the nose
cord_hole_d = 5;

$fn = 64;

module rr(x, y, w, l) {
  // rounded-corner rectangle centered at x,y
  translate([x - w/2, y - l/2, 0])
    hull()
      for (px = [corner_r, w - corner_r])
        for (py = [corner_r, l - corner_r])
          translate([px, py, 0]) cylinder(r = corner_r, h = sled_t);
}

module board_holes() {
  for (p = board_holes)
    translate([board_off_x + p[0], board_off_y + p[1], -1])
      cylinder(d = board_hole, h = sled_t + 2);
}

difference() {
  union() {
    // side rails
    for (s = [-1, 1])
      rr(sled_w/2 + s*(sled_w/2 - rail_w/2), sled_l/2, rail_w, sled_l);
    // rungs: nose, board zone x2, battery zone x2, tail
    for (lx = [rung_w/2, 60, 110, 190, 240, sled_l - rung_w/2])
      rr(sled_w/2, lx, sled_w, rung_w);
  }

  board_holes();

  // battery strap slots: two pairs across the battery zone
  for (sx = [strap_x, strap_x + 60])
    for (s = [-1, 1])
      translate([sled_w/2 + s*(sled_w/4), sx, -1])
        cube([strap_w, strap_len, sled_t + 2], center = true);

  // extraction cord hole at nose
  translate([sled_w/2, rung_w/2, -1])
    cylinder(d = cord_hole_d, h = sled_t + 2);
}
