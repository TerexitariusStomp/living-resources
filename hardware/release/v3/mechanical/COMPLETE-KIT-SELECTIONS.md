<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# EcoCell v3.2 complete-kit engineering selections

Status: **engineering selections frozen for risk-accepted experimental
ordering**. These selections make complete land and water node kits
specifiable and purchasable for the operator's own experimental builds.
They are not production approval, certification evidence, or validated
design: every item carries a validation-on-arrival requirement, and all
`RELEASE-GATES.md` evidence gates remain open. Where no selection was
physically verifiable, the conservative choice was made and the residual
risk is stated.

Interface facts verified against the released PCB/netlist (pcbnew inspection
of `ecocell-v3.kicad_pcb`):

- `J2` solar input (JST PH 2-pos): pin 1 = `VIN_RAW`, pin 2 = GND.
- `J3` battery (JST PH 3-pos): pin 1 = `VBAT_RAW` (pack +), pin 2 = `BAT_VM`
  (pack −, through the on-board XB8089AF protection path), pin 3 = `NTC_BAT`
  (to CN3165 `TEMP` via the R3 divider node).
- `J9` = LoRa U.FL, `J10` = 2.4 GHz U.FL, `J11` = GNSS U.FL — all three
  antennas are off-board and therefore kit items.
- `J5` camera FPC at board coordinate (10.5, 45) mm, component side faces
  the enclosure lid in the land build.
- CN3165 input range is 4.4–6.0 V, absolute maximum 6.5 V (Consonance
  datasheet). This constrains the solar panel selection below.

## SEL-BAT-1 — battery pack (shared, frozen spec, stock-part revision)

**Stock commodity part — no custom pack assembler required.** Three-wire
NTC 1S2P 18650 packs are standard catalog items (the NTC is load-bearing:
it drives the CN3165 `TEMP` hardware charge-inhibit, so it is a hard
requirement, not a nicety). Reference sources, not endorsements:
batteryint.com 6600 mAh 1S2P offered with a **PH2.0-3pin** connector
option (exact connector family/pitch), Amazon/AliExpress XINLANTECH-type
5200 mAh equivalents in PH2.0/3P or XH2.54/3P at ~US$17–21. Prefer the
PH2.0-3pin variant so no connector swap is needed; an XH2.54 pack is
rejected mechanically — do not adapt XH onto the board.

Required specification:

- configuration: 1S2P 18650, 3.6/3.7 V nominal, 5000–6800 mAh
- wiring: 3-wire — pack +, pack −, and 10 kΩ-class NTC thermistor between
  the NTC wire and pack −
- connector: JST PH 2.0 mm 3-position (PHR-3 compatible), any pinout
  order — see the mandatory reorder procedure below
- protection: pack-level PCM **required** as redundant protection in series
  with the on-board XB8089AF path; continuous capability ≥ 2 A
- dimensions: ≤ 70 × 40 × 20 mm (land plate bay)

### Mandatory bench adaptation + verification (gate before any connection)

Commodity packs ship with arbitrary pin order, and the NTC beta curve is
vendor-unknown. Both are handled at the bench — never connect a pack that
has not passed all four steps:

1. **Pinout measurement**: with a multimeter, identify which contact is
   pack + vs pack − (≈3–4.2 V between them) and which is NTC (≈8–12 kΩ to
   pack − at 20–25 °C ambient). Record the colors/positions.
2. **Reorder if needed**: JST PH contacts lift with a pin or needle —
   press the plastic locking tang through the housing window, slide the
   contact out, reinsert in the order pin 1 = +, pin 2 = −, pin 3 = NTC.
   This is a two-minute no-solder step. If a contact or tang is damaged,
   the housing+contact set costs pennies — replace, never force.
3. **Re-measure after reordering**: confirm pin 1→2 reads positive pack
   voltage and pin 3→2 reads the NTC resistance. A reversed pack destroys
   the board and is a fire risk — this re-measure is not optional.
4. **NTC acceptance window**: ambient resistance must read 8–12 kΩ at
   20–25 °C. Outside that window the thermistor is wrong-spec or absent —
   reject the pack. Note honestly: commodity NTC beta is typically B3435
   or B3950 unmarked, so the CN3165 charge-inhibit temperatures are
   approximate until characterized; the supervised first charge already
   required covers this, and production packs remain a traceable-spec
   item regardless.

Residual risk, unchanged: charge-current/thermal behavior unmeasured —
first charge must be supervised on the bench with a bench supply or the
solar input watched, never unattended. Production deployment still
requires traceable cells with UN38.3/IEC 62133-2 evidence, which stock
commodity packs do not provide — this selection is for the operator's own
experimental first articles only.

## SEL-PWR-1 — solar input (land, frozen spec)

- panel: monocrystalline, 5 W class, **Vmp 5.0–5.5 V, Voc ≤ 6.2 V at
  25 °C** — the Voc ceiling is hard because CN3165 absolute maximum input
  is 6.5 V; cold-weather Voc rises ~0.3 %/°C and must be verified against
  that ceiling on the first article before unattended outdoor connection
- cable: fixed 2-core round jacketed lead, 2–3 m, jacket OD 3.5–5.5 mm
  (must clamp in the NGM12-DGY gland range 3–6.5 mm), terminated JST PHR-2,
  pin 1 = +, pin 2 = − (matches J2)
- no USB-regulated-output panels: their regulation behavior under the
  CN3165 adaptive-input load is uncharacterized; the raw panel is the
  pairing the charger IC is designed for

Rationale: 5 W gives roughly 2× margin over the ~2.5 W charge-input draw
estimate in full sun. Validation on arrival: measure panel Voc and Vmp in
sun, confirm ≤ 6.2 V, confirm polarity before connection. Residual risk:
cold bright-morning Voc overshoot; mitigation is the D1 clamp plus the
first-article measurement — if Voc exceeds 6.2 V the panel is rejected.

## SEL-RF-1 — land antenna kit (frozen specs, experimental use)

- LoRa whip: 902–928 MHz, SMA-male, 2–3 dBi, VSWR < 2, length < 200 mm.
  Paired with the RAK3172-T bearer for the operator's own experimental use;
  certification pairing remains an open gate for any sale/third-party use.
- LoRa pigtail: pre-crimped RG-316 assembly, U.FL plug to SMA-female
  bulkhead rear-mount jack, 100–150 mm. Commodity assemblies are accepted
  for experimental units with the immersion test as the verification; the
  Amphenol 132284-12 IP67 bulkhead remains the production upgrade path.
- GNSS: passive ceramic patch 25 × 25 mm, 1575.42 MHz RHCP, U.FL, 100 mm
  cable, adhesive mount inside the polycarbonate lid, sky-facing.
  VALIDATION REQUIRED: confirm on first article whether the
  ATGM332D-6N-74 variant performs adequately with a passive patch or
  requires an active antenna; if fix performance is inadequate, substitute
  an active patch (28 dB LNA class) by ECO after confirming the module's
  antenna-supply configuration.
- 2.4 GHz: U.FL adhesive FPC patch antenna, 2.4–2.5 GHz, mounted inside
  the polycarbonate lid ≥ 20 mm from the GNSS patch and the battery.

## SEL-PEN-1 — land penetration coordinates (released, nominal)

Coordinates are released in `PENETRATION-LAYOUT-LAND.csv` in the same frame
as P3. They are nominal first-article candidates: the Hammond insert
pattern, gland protrusion vs adapter-plate clearance, and camera flex reach
are all verified on the physical enclosure **before drilling**. This is
the same verify-first pattern already used for P3; drilling never happens
before the enclosure and plate are in hand and measured. Coordinate logic:

- P1 solar gland near the service-loop end, ≥ 15 mm from other holes
- P2 LoRa bulkhead at the opposite end, ≥ 30 mm cable separation from the
  solar lead per the design's RF placement rule
- P4 harness blanking plug adjacent to P1's end for a future combined
  harness/solar cable dress
- P5 camera window on the lid over the J5 board region (board J5 at
  (10.5, 45) mm + plate origin (20, 10) + plate centering margin ≈ (6, 6)
  mm interior offset); the flex cable allows final module positioning, so
  the window position has ±20 mm placement freedom — verify with the actual
  flex before cutting

## SEL-CAM-1 — camera window (frozen spec, serviceable revision)

Revised for consumer repairability (REPAIRABILITY.md rule 1: no permanent
process across a module boundary — the adhesive-bonded window violated
this because a scratched window meant enclosure-lid surgery).

- window: UV-stable cast acrylic disc Ø 20 × 2 mm, edges de-burred —
  commodity laser-cut part, consumable spare
- retention: mechanical compression bezel — two-part machined/printed
  acetal or UV-stable nylon ring set: outer bezel ring + inner backing
  ring clamping the disc against a Ø 21 × 1.5 mm silicone or EPDM O-ring
  face seal, four M3 stainless screws into brass heat-set inserts or
  nuts. Compression seal replaces adhesive entirely; the joint is
  disassemblable with a Phillips screwdriver and the disc is a ~$3 spare
- aperture: Ø 14 mm in lid at the P5 coordinate; internal matte-black
  shroud ring around the module face (adhesive foam ring is internal,
  not a seal — cosmetic consumable, replaceable)
- validation: immersion witness test of the compression joint on the
  empty enclosure before electronics installation — the test method is
  unchanged, only the joint physics changes; O-ring compression set is
  a wear item inspected at every service; focus/exposure check with the
  camera running

## SEL-WET-1 — water wet-cap penetrations (frozen process spec)

- P1/P2 bores: 10.0 mm through the wet cap as already modeled
- cable (P1 hydrophone): polyurethane-jacketed underwater instrument cable,
  2 × 0.25 mm² + overall shield, jacket OD 4.5 ± 0.5 mm, continuous-length
  (no splices in the wet run), terminated inside to the JST GH harness
- potting: slow-cure marine epoxy (Loctite Epoxy Marine class), potting
  length ≥ 25 mm inside the bore with the jacket stripped-back section
  abraded and degreased per the qualification protocol below
- qualification protocol (mandatory, do-it-yourself executable): pot one
  sacrificial cable sample in a scrap bore, cure 7 days, then (a) pull test
  — no jacket slip at 50 N, (b) pressure-proof the sample cap at 4.5 bar /
  60 min with witness paper per ENCLOSURE-WATER-DESIGN §7 before any
  production cap is potted. Epoxy/jacket incompatibility shows up here,
  not at the site.
- P2 in logger configuration: the same potting process applied to a
  jacketed dummy cable section (the potted dummy), never a loose plug

## SEL-WET-2 — permanent service plug (frozen design)

Simple machined part replacing the temporary stainless proof screw after
the pressure test:

- body: POM-C, external thread M6 × 1.0, thread length 10 mm, head Ø 12 ×
  4 mm with a 3 mm hex or wide slot for removal
- seal: FKM O-ring 6 mm ID × 1.5 mm CS face-seated in a 0.9 mm deep groove
  on the head underside (15–20 % squeeze against the cap face); silicone
  grease at assembly
- the cap face around the M6 port must be flat and smooth (Ra ≤ 3.2 µm);
  torque finger-tight + 1/8 turn — the O-ring is the seal, not thread torque
- validation: repeat the 4.5 bar / 60 min proof with the plug installed
  per ENCLOSURE-WATER-DESIGN §7 step 3 — already mandatory

## SEL-HYD-1 — hydrophone wet head (experimental fabrication spec)

The v3.2 board front end is a unity-gain buffer for **externally
conditioned** signals only (see DESIGN-v3.2-PRODUCTION.md analog
limitation). No validated conditioned hydrophone head design exists.
For experimental water units the build is:

- element: 27 mm PZT piezo disc, wired differentially to the shielded pair,
  potted in the same marine epoxy system inside a small acoustically-open
  cap geometry (epoxy face thickness ≤ 2 mm over the disc face)
- signal expectation: unamplified piezo level into the unity-gain buffer —
  sensitivity and noise floor are uncharacterized; this head is an
  experiment, not a measurement instrument
- validation: bench comparison against any reference hydrophone or
  speaker-coupled water bath; record frequency response if equipment allows
- honest status: audio capture firmware does not exist yet either — the
  hydrophone path end-to-end is a development item. Water first articles
  are pressure-housing and logger validation units that happen to carry
  the experimental head.

## SEL-C4D-1 — C4D disposition (deferred)

C4D is formally removed from the v3.2 first-article water build: no
electrode/head design exists, through-wall coupling is unvalidated, and
the interface electronics are not on this PCB. The C4D electrode rings are
not ordered. This is a scope decision, not a failure — C4D returns as a
future revision item with its own design and validation program. The water
node's first-article purpose is pressure-housing validation plus retrieved
logging.

## SEL-MNT-1 — land pole mounting (frozen spec)

- Hammond 1554FT foot kit into the enclosure's out-of-gasket wall holes
- backplate: 316 stainless or powder-coated aluminum flat bar, 40 mm wide
  × 3 mm × enclosure width, drilled for two M6 U-bolts covering 40–90 mm
  poles — commodity U-bolt kits are acceptable; isolate stainless fasteners
  from galvanized pole hardware with nylon washers
- mount tilt ≥ 15° so the penetration face sheds water, per the design

## Items deliberately not selectable yet

- identity labels, regulatory marks, quick-start print: depend on market
  and certification outcome — correctly blocked for deployment, irrelevant
  to experimental builds
- conformal coating: excluded from first articles by design (blocks rework)
- any production/pilot quantity: remains gate-controlled
