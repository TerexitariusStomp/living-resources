<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# EcoCell Ocean R0 production disposition

**Disposition: CLOSED — rejected for production and superseded by v3.**

This record no longer represents an active Ocean R0 production-release
program. The detailed rationale is in
`OCEAN-R0-DISPOSITION.md`. The successor evidence and remaining physical /
external gates are tracked in `../v3/RELEASE-GATES.md`.

## Meaning of this closure

The R0 gates are closed by rejection/supersession, not by approval. Do not
interpret the absence of `HOLD`, `OPEN`, or `REVIEW` rows below as evidence
that the board is manufacturable, safe, qualified, or saleable. No new Ocean
R0 production or prototype purchase order should be placed from this package.

## Verified CAD and package evidence retained for reference

- The routed PCB remains the historical source of truth for the R0 pad/net
  and footprint data. The schematic and KiCad netlist are generated from it.
- Current checks established artifact consistency only: configured PCB DRC
  clean, schematic ERC clean, and PCB/schematic parity at 122 components /
  385 connected pads.
- The fabrication ZIP integrity, controlled BOM/CPL coverage, and release
  manifest are machine-checked. These checks do not establish electrical
  operation, safety, supplier acceptance, or product qualification.
- The TP4056 `CE`-to-`VIN` ECO and the pack-NTC/current reference ECO are
  routed in the reference copper and machine-checked. They correct the
  schematic-level enable/TEMP/current defects only; they do not establish
  measured charger behavior, pack thermal coupling, safety, or qualification.
- `TP_EN` and `TP_BOOT` expose the ESP32-S3 reset/enable and GPIO0 boot strap
  for service probing. They do not constitute a validated production
  programming fixture.

## Final disposition of the former production gates

| Former gate | Final R0 status | Closure basis |
|---|---|---|
| Microphone lifecycle | CLOSED — REJECTED | ICS-43434 is EOL; no defensible pin/software-compatible paper substitution was established. R0 production rejected. v3 uses an active assembler-stocked microphone substitution pending acoustic validation. |
| Power-stage sizing | CLOSED — REJECTED | Required pump/audio/load inputs and a production-suitable converter layout are absent; the boost hot-loop geometry requires relayout. v3 replaces the architecture and carries measured validation as an open gate. |
| Capacitor derating | CLOSED — REJECTED | Exact effective-capacitance closure is impossible without reviewed minimum rail capacitance and load-transient requirements. R0 values/placement are not production authority. |
| TP4056 charge enable | CLOSED — REFERENCE ECO | `CE` is routed to charger `VIN` in the reference board and machine-checked. Independent review/first-article validation will never be performed for a production R0 because the program is rejected. |
| Charger, battery temperature, and regulator safety | CLOSED — REJECTED | The reference TEMP ECO now adds a 3-pin pack-NTC input, 4.75k/44.2k divider, and lower charge current with DRC/parity-clean copper. It remains an unvalidated patch on a rejected layout; production closure is still rejection. v3 uses a reviewed charger architecture with pack NTC and protection; physical validation remains open there. |
| Remaining part sourcing | CLOSED — REJECTED | Generic/EOL/uncontrolled parts cannot be approved retroactively. Sourcing requirements move to the v3 controlled BOM and quote process. |
| Programming and test access | CLOSED — REJECTED | Reference test pads now expose `EN` and GPIO0/`IO0` and are machine-checked, but there is still no validated production fixture or connector and native USB is unavailable. v3 provides a planned test-pad interface; fixture validation remains open there. |
| Electrical design review | CLOSED — REJECTED | The generated schematic is connectivity evidence, not design authority. R0 will not receive production design-review sign-off. |
| PCB geometry audit | CLOSED — REJECTED | The audit findings and power/decoupling geometry require wholesale relayout rather than piecemeal snapping. v3 is the relayout path. |
| Supplier DFM/DFT | CLOSED — SUPERSEDED | No R0 supplier production review will be commissioned. v3 has draft assembler evidence but still requires its own production DFM closure. |
| First article | CLOSED — SUPERSEDED | No R0 production first article will be built. v3 first-article evidence remains open. |
| Product qualification | CLOSED — SUPERSEDED | No R0 product qualification will be performed. v3 product qualification remains open. |
| Release approval | CLOSED — REJECTED | R0 release approval is denied by this engineering disposition. |

## Standing rules

1. Do not place a production-volume or new-prototype PO for Ocean R0.
2. Do not mark R0 units saleable, deployable, or field-qualified.
3. Do not use the R0 fabrication ZIP except for historical comparison or a
   specifically approved engineering experiment.
4. Any successor work must occur under the v3 release controls and gates.
5. Do not claim closure of independent review, physical bring-up, supplier
   acceptance, compliance, or qualification without the corresponding
   external evidence.

## Approval record

| Role | Name | Evidence / revision | Date | Status |
|---|---|---|---|---|
| Electrical design owner | Workspace engineering record | `OCEAN-R0-DISPOSITION.md` | 2026-12-09 | RECORDED |
| Independent reviewer | TBD | Not applicable to rejected R0 | TBD | NOT PURSUED |
| PCB assembler / CM | TBD | Not applicable to rejected R0 | TBD | NOT PURSUED |
| First-article test owner | TBD | Not applicable to rejected R0 | TBD | NOT PURSUED |
| Production release authority | Workspace engineering record | R0 production rejected; successor is v3 | 2026-12-09 | RECORDED |
