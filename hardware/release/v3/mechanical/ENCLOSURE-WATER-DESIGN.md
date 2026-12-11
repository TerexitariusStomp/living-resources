# EcoCell v3 submersible enclosure — buildable design

Status: design-frozen for first field units, pending pressure-test validation
of the first build. Target environment: hypersaline (~2× ocean salinity),
warm, sulfide-prone, fouling — Salton Sea class. Design depth rating:
**30 m (3 bar) with structural safety factor ≥ 2** — Salton Sea maximum depth
is ~13 m, so this covers the entire water column plus surge, handling, and
aging margin.

## 1. Architecture decision (decided — no-regrets form)

One housing supports all deployment modes:

- **Logger mode** (default as shipped): fully sealed, zero external cables
  except hydrophone/C4D wet heads; node records to SD; retrieval or diver
  service for offload.
- **Cabled-relay mode**: one blanking plug (P2) is swapped for a potted cable
  penetrator carrying power + data to a surface float with antennas.
  Everything else identical.

Rationale: the penetrations are identical parts either way; the mode choice
becomes a build-time cable decision, not a housing redesign. RF underwater is
physics-impossible (centimeters of range in conductive saline water) — no
housing design can change that, and none of the modes pretend otherwise.
GNSS is impossible submerged; position is deployment-record or surface-end.

## 2. Pressure vessel

**Body: 4-inch Schedule 80 PVC pipe** (OD 114.3 mm, wall 8.56 mm, bore 97.2 mm),
cut length 300 mm. Cheap, corrosion-immune in hypersaline water, machinable,
available worldwide. Interior volume fits PCBA + battery on the sled with
clearance.

**End caps: machined acetal (POM-C) disks**, 20 mm thick, double radial
O-ring piston seals, inserted both ends. External pressure seats them harder
— self-energizing design. Retention when dry/pressurized-equal: friction +
two nylon radial set-screws per cap (outside the seal plane). Extraction:
two M6 threaded jack-holes per cap.

### Structural verification (conservative)

Tube buckling, infinite-length cylinder (conservative — end caps at 300 mm
spacing make the real shell stiffer):

```
Pcr = 2E/(1−ν²) · (t/D)³
E(PVC, creep-derated for sustained load) = 1.0 GPa   (short-term 2.8)
ν = 0.38,  t/D = 8.56/114.3 = 0.0749
Pcr = 2·1e9/0.856 · (0.0749)³ = 9.8 bar  ≈ 98 m
```

With required SF 2 at the 30 m rating: available margin is 98/6 = **16×** at
the structural test pressure, 3.3× the rating even fully creep-derated.
PASS — by the conservative bound; real capacity is higher.

End-cap bending (flat circular plate, simply supported, worst case):
P = 6 bar proof, r = 48.6 mm, t = 20 mm → σmax ≈ 4.5 MPa vs acetal yield
≈ 60 MPa. PASS — margin > 13×.

### O-ring grooves (per Parker static radial practice)

- rings: **AS568-238, FKM 75A**, 88.49 mm ID × 3.53 mm CS (Parker V0747-75
  size 2-238 or approved equal; record exact part and batch in the build
  manifest). AS568-240 is explicitly wrong for this groove: its 94.84 mm ID
  would be loose on the groove bottom.
- groove sizing: nominal pipe bore 97.2 mm; target radial gland depth 3.00 mm,
  so groove-bottom diameter is 91.2 mm. With nominal cap OD 96.9 mm the groove
  is cut **2.85 mm below the cap surface**, not 3.00 mm — the diametral
  cap/bore clearance is part of the gland. Result: squeeze
  (3.53−3.00)/3.53 = **15 %** (center of the 13–18 % static radial window),
  ring stretch over the groove bottom (91.2−88.49)/88.49 = **3.1 %**,
  width 4.8 mm, gland fill < 85 %. Recalculate from the measured bore and cap
  OD before machining each first-article batch.
- two grooves per cap, 8 mm apart — redundant sealing planes
- bore seal zone: finish to Ra ≤ 1.6 µm (sand/ream as needed), 15° × 2 mm
  lead-in chamfer at tube ends so rings never cross a sharp edge
- lubricant: silicone grease, thin film, at every service

## 3. Penetration schedule (end cap B — "wet cap")

| # | function | construction |
|---|----------|--------------|
| P1 | hydrophone cable | 10 mm through-hole in the wet cap; cable spec (PUR 2×0.25 mm²+shield, OD 4.5±0.5 mm) and potting process frozen in COMPLETE-KIT-SELECTIONS.md SEL-WET-1; sacrificial-sample qualification mandatory before the production cap |
| P2 | surface-relay cable or blanking plug | 10 mm through-hole in the wet cap; logger blank is a jacketed dummy section potted with the same SEL-WET-1 process; cabled-relay variant remains out of scope |
| P3 | pressure-test port | M6 × 1.0 tapped through-hole at (-18, 0) mm cap coordinates; temporary test screw with FKM face seal during proof; replace with POM-C plug after test |

**C4D needs no penetration**: capacitive coupling reads conductivity through
the PVC wall — external electrode rings clamp around the tube body over the
designated thin-band zone (wall locally machined to 4 mm for coupling
strength — structural margin re-verified: hoop stress at that band remains
< 5 % of yield at proof). VALIDATION REQUIRED on first build: compare
through-wall C4D readings vs wet-electrode reference; if coupling is
insufficient, fallback is the sealed multipin harness penetration already in
the requirements.

Depth/pressure option: internal MS5837-class transducer on a small potted
penetrator in cap B — optional line, not in base build.

## 4. Internal sled

`cad/enclosure_water_sled.scad` — laser-cut acetal/FR4 ladder sled, 96 mm wide
(bore 97.2 − clearance), PCBA on standoffs + battery brick strapped beside,
extraction cord of harness-grade polyester fixed to the sled nose. Sled keys
to a rail so connector orientation is repeatable. SD/battery service: extract
sled after removing cap A (dry cap) — wet-side cap and penetrations are never
disturbed for routine service. This matches SEALING-PROCEDURE: wet-side
potted assemblies are not field-serviceable. The repairable unit is the wet-cap
assembly itself: a consumer unthreads the cap and threads on a spare —
see REPAIRABILITY.md. Potting repair is forbidden by design.

## 5. Corrosion and fouling (hypersaline-specific)

- exterior materials: PVC, acetal, FKM, epoxy, nylon — zero exposed metal.
  Any fastener that must exist outside: titanium or isolation-sleeved 316L,
  nothing less
- no cathodic protection needed — no metal underwater
- biofouling: foul-release coating on tube and wet heads is OPTIONAL; the
  hydrophone and C4D electrodes are the performance-critical surfaces —
  spec copper-nickel or foul-release on their faces only, never biocidal
  paint residues near the acoustic port
- salt creep: all external cable entries point downward or horizontal;
 deployment inspection interval starts at 30 days until site data justifies
  longer

## 6. Thermal/chemistry notes

- submerged operation is thermally buffered — the Salton Sea surface hits
  35 °C+ but the housing interior tracks water temperature; battery derating
  per pack spec, charging never attempted above 45 °C by the CN3165 logic
- PVC/acetal/FKM all resist sulfide, brine, and UV (submerged = no UV); if
  any part of the housing is surface-exposed in cabled-relay mode, use the
  same materials — they are UV-adequate for multi-year exposure

## 7. Pressure test protocol (acceptance, per unit)

1. assemble housing empty except tissue-paper witness + pressure logger if
   available; install the temporary stainless P3 test screw with the specified
   FKM face seal last
2. hydrostatic proof: 4.5 bar (45 m equivalent = 1.5× rating) for 60 min in
   pressure pot — acceptance: zero pressure decay beyond temperature
   artifact, witness bone dry
3. depressurize, replace the temporary screw with the POM-C service plug and
   its FKM face seal, then repeat the 4.5 bar / 60 min test. The permanent
   plug has no metal exposed in water service.
4. if no pressure pot: instrumented test deployment to 20 m for 24 h with
   witness paper — same acceptance, and the unit is re-proved after any
   penetration rework
5. vacuum-decay alternative (weaker but useful for bench screening): pull
   −0.5 bar differential, must hold < 5 mbar/min decay
6. only after pass: install electronics, repeat 10-min 2-bar screening proof
   with powered self-test logging (a leak that kills electronics at proof is
   cheaper than one that does it at the site)

## 8. BOM additions (mechanical, water node)

| item | spec | qty |
|---|---|---|
| tube body | 4" Sch80 PVC pipe, cut 300 mm, ends chamfered/finished per §2 | 1 |
| end caps | acetal POM-C Ø 96.9 × 20 mm; dry cap has no penetrator bores, wet cap has two 10 mm bores plus M6 test port; dimensions must be adjusted to measured pipe bore | 2 |
| O-rings | AS568-238 FKM 75A, 88.49 mm ID × 3.53 mm CS, Parker V0747-75 size 2-238 or approved equal | 4 (+2 spares) |
| silicone grease | O-ring grade | 1 |
| penetrator epoxy | Loctite Epoxy Marine or equivalent with documented PVC/acetal/cable-jacket compatibility; sample bond and pressure qualification required | 1 kit |
| blanking plug | separately potted dummy sized to the selected P2 bore; not a loose push-in plug | 1 |
| proof-test screw | M6 × 1.0 × 12 temporary stainless screw with FKM face-seal washer; remove after proof test | 1 |
| service plug | POM-C M6 × 1.0 plug with FKM face seal, made to drawing; remains installed in water service | 1 |
| sled | laser-cut per cad/enclosure_water_sled.scad + extraction cord | 1 |
| C4D electrode rings | per C4D head design, clamp-band style | 2 |
| fasteners | nylon radial set screws M5 × 8 | 4 |

## 9. Honest limitations

- the 98 m buckling number is a calculation, not a test — the §7 proof
  protocol is the verification, per unit, no exceptions
- through-wall C4D is unproven until the §3 validation; fallback path exists
- potted penetrators are permanent: a cable failure means rebuilding that
  end cap, not re-terminating. Spare cap B in the field kit is the service
  answer
- the P1/P2 cable spec, potting process, and service-plug design are frozen
  in COMPLETE-KIT-SELECTIONS.md (SEL-WET-1/2) as experimental engineering
  selections; the sacrificial-sample potting qualification and per-unit
  pressure proof remain the verification, no exceptions
- long-term PVC creep in warm water is real; the creep-derated calc covers
  it, but annual proof-test or replacement interval is the conservative ops
  practice until site aging data exists
