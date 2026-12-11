<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# ECO — TP4056 Charge Enable


> **Ocean R0 disposition:** rejected for production and superseded by v3.
> This document is retained for historical/reference use only. It is not
> authorization to fabricate, assemble, charge, deploy, or sell Ocean R0.

**Status: ROUTED / SUPERSEDED — copper correction retained as reference;
Ocean R0 production is rejected, so independent-review, CM, and first-article
approval will not be pursued for this board.**

## Finding

Top Power TP4056-42-ESOP8 pin 8 is the active-high `CE` input. The originally
released PCB mapped `U_CHG.8` to `GND`, forcing the charger into shutdown. PCB
DRC, ERC, and generated schematic parity did not detect the functional error
because the as-built artifacts consistently reported that same net.

## Electrical correction

Connect `U_CHG.8` (`CE`) to `VIN`, the same charger supply connected to
`U_CHG.4` (`VCC`). This is the preferred source because it enables charging
when the charger input is present without relying on `VBAT`, `EN_BOOST`, or
another battery-derived rail. The design owner must approve this intent; any
alternate source needs an explicit review of power-up, power-down, absent-pack,
and deeply discharged-pack behavior.

## Layout and release constraints

- Implemented by `tools/pcb/eco_tp4056_ce.py`: the three-segment local
  `U_CHG.8`-to-GND escape was removed, `U_CHG.8` was reassigned to `VIN`,
  and a 0.20 mm outer-layer copper connection with two through vias was
  added to the existing `U_CHG.4`/`VIN` copper. Charger placement was not
  changed and no shorts or clearance rules were waived.
- Current verification after regeneration: `U_CHG.8=VIN`, `U_CHG.4=VIN`,
  PCB DRC reports 0 violations and 0 unconnected pads, schematic ERC reports
  0 errors/warnings, and PCB/schematic parity passes 122 components / 385
  connected pads after the subsequent TEMP reference ECO.
- Do not use the charger or apply charge voltage to `J_PWR` until the ECO is
  independently checked and approved. `ECO-TP4056-TEMP.md` separately adds
  the reference pack-NTC input/divider and lowers charge current, but charger
  thermal path, pack integration, independent review, and first-article
  validation remain unresolved.

## Acceptance evidence

1. **CAD complete; review open.** The board pin/net report shows
   `U_CHG.8=VIN` and `U_CHG.4=VIN`; an independent reviewer must still
   verify the TP4056 pin-function mapping.
2. **CAD complete.** PCB DRC reports no shorts, clearance violations, or
   unconnected pads; schematic ERC and PCB/schematic parity pass after
   regeneration.
3. **CAD/package complete.** Gerbers, drills, BOM, CPL, assembly drawings,
   ZIP, and manifests are regenerated from this ECO revision and pass
   package-integrity checks.
4. **Open.** A serialized first article verifies `CE` behavior and charger
   operation with a current-limited battery emulator and approved pack
   configuration. Charger TEMP, pack protection, current, and thermal limits
   receive separate documented sign-off before any battery is charged.
5. **Open.** Electrical design owner, independent reviewer, and CM record
   approval against the exact ECO revision.

## Approval record

| Role | Name | ECO revision | Date | Status |
|---|---|---|---|---|
| Electrical design owner | TBD | TBD | TBD | OPEN |
| Independent reviewer | TBD | TBD | TBD | OPEN |
| PCB assembler / CM | TBD | TBD | TBD | OPEN |
