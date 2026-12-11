# EcoCell v3 land enclosure — buildable design

Status: design-frozen as an engineering candidate only, pending first-article
fit, modified-enclosure ingress testing, acoustic validation, corrosion
review, and independent mechanical approval. It is not approved for field
units. Ingress target: IP67 minimum (base enclosure independently rated IP68 /
NEMA 4X/6P). All penetrations degrade the factory rating — every penetration
below is specified to re-establish IP67 or better, but that re-established
rating remains unproven until the per-unit tests in this document pass.

## 1. Base enclosure (verified purchasable)

**Hammond 1554H2GY** — 180 × 120 × 60 mm light-gray polycarbonate (RAL 7035)

- independently tested IP66/IP67/IP68, NEMA 4, 4X, 6, 6P, 12, 13
- UV-stabilized, UL94-5VA, IK08 impact, −40…+110 °C
- tongue-and-groove silicone gasket, M4 stainless captivated lid screws
  threading into stainless bushings (repeated service safe)
- integral M3 brass inserts + PC-board standoffs inside; wall-mount holes
  OUTSIDE the gasket channel (mounting never breaks the seal)
- ~$18, stock item (Hammond/distributors)

Larger alternative if cable dressing is tight in pilot build: next size up in
the same series (same ratings, same interface design scales directly).

Why polycarbonate, not metal: RF-transparent lid allows internal GNSS and
2.4 GHz antennas — zero RF penetrations except the LoRa bulkhead. No corrosion,
no galvanic pairing concerns, lighter, cheaper.

## 2. Internal layout (dimensions in mm, enclosure inner volume ≈ 172 × 112 × 46 usable)

```
        172 (internal X)
  ┌───────────────────────────┐
  │ ┌────────────────┐ batt   │   lid is UP in normal pole mount;
  │ │ EcoCell PCBA   │ brick  │   board component side faces lid
  │ │ 110 × 80       │ 1S xP  │
  │ │ on 8 mm stand- │ ~20 th │
  │ │ offs over plate│        │
  │ └────────────────┘        │
  │  cable service loop zone  │
  └───────────────────────────┘
    penetrations on DOWN face
```

- **Adapter plate** (`cad/enclosure_land_plate.scad`): 3 mm acetal or FR4,
  bolted to the enclosure's four integral M3 inserts; PCBA mounts to the plate
  on M2.5 × 8 mm nylon standoffs through the board's verified trapezoidal
  H1–H4 mounting holes (not corner holes). Plate
  carries a milled/printed **acoustic channel** aligning the MK1 bottom-port
  hole to the vent cavity (§4).
- **Battery** beside the PCBA, not under it: keeps total stack ≤ 40 mm,
  isolates cell heat from the sensors, and leaves the board edge connectors
  reachable. Restrained by plate-mounted clip + foam pad; service by lid
  opening — no battery penetration.
- Cable service loop zone along the short edge: every cable gets ≥ 40 mm
  loop before its gland so lid opening never strains a wire.

## 3. Penetration schedule (all on the downward-facing wall when mounted)

| # | Function | Part spec | Hole | Notes |
|---|----------|-----------|------|-------|
| P1 | solar input 5 V | HellermannTyton NGM12-DGY, PA66 IP68, clamping 3–6.5 mm, locknut + washer included | Ø12.3 | cable enters downward; drip loop outside |
| P2 | LoRa antenna | Amphenol RF 132284-12 IP67 SMA rear-mount bulkhead, RG-316 crimp pigtail; approved whip remains unselected | Ø6.5 per drawing | strain-relieve pigtail to plate within 40 mm |
| P3 | acoustic vent / pressure equalization | GORE Protective Vent VE81221 adhesive ePTFE, oleophobic, 12.5 mm ID × 21.5 mm OD, interior mount; IP68 rating is housing/installation dependent | Ø12.0 through-hole, deburred and cleaned per vent installation guide | see §4 — this is the mic path AND the enclosure breather |
| P4 | land-sensor harness (optional) | Partex BPM16LG-Q10 M16 × 1.5 PA66 IP68 blanking plug; substitute matching gland only for a validated harness | Ø16.3 | ships plugged |
| P5 | camera window | laser-cut UV-stable cast acrylic disc Ø 20 × 2 mm, bonded full-perimeter with structural acrylic adhesive, behind-lid | aperture Ø 14 in lid | camera module (J5 FPC) foam-taped behind window; matte black internal shroud ring kills glare |

Penetration count is deliberately minimal: no USB-C external access (service
by lid opening), no power switch through the wall, no status LED window in v1
(self-test reported over radio instead).

Hole placement rules: no hole within 15 mm of another, 12 mm of a wall corner,
or anywhere inside the gasket channel footprint. All holes drilled/reamed —
never punched (polycarbonate crazes). Deburr, then isopropyl-clean before
fitting seals. `PENETRATION-LAYOUT-LAND.csv` now carries nominal released
coordinates for all five penetrations per SEL-PEN-1 in
`COMPLETE-KIT-SELECTIONS.md`. Every coordinate is a first-article candidate:
verify the physical enclosure insert pattern, gland/plate clearances, pigtail
routing and camera flex reach before drilling any hole.

## 4. Acoustic path (the detail that decides mic quality)

MK1 is bottom-ported: sound enters through the PCB hole into the mic. Path:

```
outside air → ePTFE membrane (P3) → vent cavity (plate underside, ~ Ø12 × 3 mm)
            → plate acoustic channel Ø 5 → foam gasket ring (Ø 6 ID, Ø 10 OD,
              1.5 mm thick, closed-cell) compressed against PCBA underside
              around the MK1 board hole → mic
```

- the foam ring is the acoustic seal: without it the mic hears the enclosure
  interior (box resonance, fan-less but still colored) instead of the world
- plate channel and cavity must be smooth — no drill burrs (they whistle)
- the membrane attenuates high frequencies slightly; swept-frequency
  validation is already a KIT-BOM requirement — record the membrane part in
  the calibration manifest so field units are consistent
- insect/debris: the membrane itself is the barrier; no open mesh needed

## 5. RF placement

- GNSS patch: adhered to underside of lid (polycarbonate is transparent at
  1.5 GHz), sky-facing in normal mount, ≥ 10 mm from the battery brick,
  cable to U.FL
- 2.4 GHz: per WROOM grant configuration, internal against lid wall
- LoRa: external whip on P2 — never inside the box (ground-plane interaction
  and the certified pairing require the external antenna)
- keep the LoRa whip ≥ 30 mm clear of solar cable and mounting metalwork

## 6. Mounting

Use the enclosure's out-of-gasket wall holes with the Hammond 1554FT foot kit
into a pole/backplate bracket (drainage-tolerant: 15°
minimum tilt so the penetration face sheds water, no upward-facing cups).
Strap or U-bolt to poles 40–90 mm. Fasteners: A4/316 stainless, isolation
washers against any galvanized pole hardware.

## 7. BOM additions (mechanical, land node)

| item | spec | qty |
|---|---|---|
| enclosure | Hammond 1554H2GY | 1 |
| foot kit | Hammond 1554FT | 1 |
| adapter plate | acetal/FR4 3 mm CNC-milled per cad/enclosure_land_plate.scad; release STEP/STL with quote | 1 |
| standoffs | M2.5 × 8 mm hex female/female nylon, Kang Yang HP2.5-8 or approved equal; nylon screws/nuts — metal hardware not approved at the non-plated holes | 4 |
| gland M12 | HellermannTyton NGM12-DGY, PA66 IP68, 3–6.5 mm clamping, locknut included | 1 |
| blanking plug M16 | Partex BPM16LG-Q10, PA66 IP68 with locknut + sealing washer | 1 |
| SMA bulkhead | Amphenol RF 132284-12 IP67 rear-mount crimp jack on RG-316 pigtail, U.FL termination at PCBA end; whip requires antenna-pair certification evidence before sale | 1 |
| acoustic vent | GORE VE81221 adhesive ePTFE, 12.5 mm ID × 21.5 mm OD | 1 (spare 1) |
| camera window | UV-stable cast acrylic disc Ø 20 × 2 mm; adhesive system not selected until polycarbonate compatibility, cure, optical quality and ingress are tested | 1 |
| foam gasket ring | closed-cell Ø 6 × 10 × 1.5 mm | 2 (1 spare) |
| fasteners | A4 stainless + nylon isolation washers | set |
| battery restraint | plate clip + foam pad | 1 |

## 8. Assembly / verification gates

1. use only the signed, revision-controlled penetration drawing based on
   `PENETRATION-LAYOUT-LAND.csv`; inspect the actual enclosure insert and
   gasket geometry before drilling. The candidate CSV is not fabrication
   authorization by itself.
2. leak-test empty box before electronics: close, immerse 1 m / 30 min,
   tissue-paper witness inside — any moisture = rework seals
3. fit plate + PCBA + battery; dress cables with service loops
4. acoustic check: pink-noise source at 1 m, compare against unenclosed
   reference board; > 6 dB loss anywhere in 1–8 kHz = disassemble and fix
   the foam-ring seal
5. close per SEALING-PROCEDURE.md (gasket inspection, cross-pattern torque)
6. final: self-test, radio profile, photo log per install-interface record

## 9. Known limitations (honest)

- IP67 base rating is factory-tested for the unmodified box; the modified
  enclosure's rating rests on the gland/bulkhead/vent parts and workmanship
  — the §8 immersion test is the verification, per unit
- polycarbonate at −40 °C is rated, but the battery is not: pack spec
  governs the real low-temperature limit
- condensing humidity inside a sealed box is managed by the ePTFE vent
  (equalizes pressure, blocks liquid) plus a 1 g desiccant pouch per service
