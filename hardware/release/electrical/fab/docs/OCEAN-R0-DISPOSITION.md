<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# EcoCell Ocean R0 disposition — rejected for production

**Decision:** the Ocean R0 electrical board is closed as a production
candidate. It is retained as a historical engineering prototype/reference
package only. The successor electrical architecture is `hardware/release/v3`.

This is a rejection, not a production approval. No Ocean R0 board may be
quoted for new production, sold, or deployed as a product. Existing files may
be used for engineering archaeology and controlled comparison only.

## Why rejection is the engineering closure

The R0 package is internally consistent enough to pass its configured DRC,
ERC, parity, BOM/CPL, and archive checks. Those checks do not overcome the
following design-level findings:

1. **Battery-charge safety remains architectural even after the reference
   TEMP ECO.** The original board had a fixed TEMP pull-down and a two-wire
   power-only battery connector. `ECO-TP4056-TEMP.md` now adds a 3-pin
   pack-NTC input, a 4.75k/44.2k divider, and a reduced charge current with
   DRC-clean copper. That is a useful reference correction, but it is still
   an unvalidated patch with long/nontrivial routing on a board whose power
   layout is fundamentally prototype-grade. It does not establish pack thermal
   coupling, measured thresholds, charger thermal margin, or qualification.
2. **The power-converter layout is not production-suitable.** The MT3608
   boost converter, its inductor, and its input/output capacitance are widely
   separated rather than forming tight hot loops. Correcting this is a power
   stage relayout, not an incremental ECO. In addition, pump current and
   acoustic load requirements are not sufficiently specified to close the
   inductor/switch sizing gate honestly.
3. **Decoupling and rail geometry are prototype-grade.** Several bulk and
   high-frequency capacitors are far from the loads they serve. Moving them
   correctly would amount to a board relayout.
4. **Programming/test access is not production-suitable.** UART0 is present,
   and reference test pads now expose `EN` and GPIO0/`IO0` for service
   probing. However, there is still no validated fixture, no production
   programming connector, no ESD/cycle-life evidence, and native USB is
   unavailable because the USB-capable ESP32-S3 pins are allocated elsewhere.
   Production programming requires a redesigned interface or validated
   fixture that does not exist.
5. **The microphone is end-of-life.** ICS-43434 is not a defensible new
   production design-in. The research candidates are either not pin/software
   compatible or lack sufficiently independent lifecycle evidence; none can
   be substituted as a paper-only change.
6. **The light sensor and pump flyback are not production-specified.** The
   GL5528 is a generic CdS part without an exact controlled source or market
   compliance evidence. The pump flyback diode cannot be selected without
   measured/specified pump stall current, inductance, reverse voltage, and
   thermal boundary conditions.
7. **The generated schematic is connectivity evidence, not design
   authority.** It was reconstructed from copper. It does not replace a
   maintained component-level schematic reviewed against manufacturer
   datasheets.
8. **Missing product inputs make some gates impossible to close.** Minimum
   rail capacitance, maximum load transients, pump/speaker duty, ambient
   temperature, enclosure thermal path, pressure/ingress requirements, and
   compliance markets were not specified for R0. Inventing those values would
   be fabrication of evidence.

The correct engineering disposition is therefore to stop investing in an
R0 production patch and carry the requirements into the successor design.

## Successor evidence and remaining truth

The v3.2 design record (`../v3/DESIGN-v3.2-PRODUCTION.md`) already replaces
the R0 architecture in the relevant areas:

- CN3165 charger with pack-NTC temperature input, programmed charge current,
  and an independent battery-protection device.
- A buck-boost system rail rather than the R0 boost/LDO-split architecture.
- USB-C input protection, ideal-diode ORing, load switches, and explicit
  power-rail constraints.
- Test-pad access for U5 SWD/UART and ESP32-S3 boot/UART control.
- An active, assembler-stocked microphone substitution selected during the
  v3 substitution surgery.
- Controlled BOM/CPL generated from one source revision, JLC draft-package
  verification, rotation preview evidence, and machine-enforced parity.

Those are design/documentary improvements only. They do **not** close
first-article bring-up, independent human review, supplier production DFM,
firmware-on-hardware validation, RF/EMC, battery certification, mechanical
fit, environmental qualification, or final release approval. Those remain
open in `../v3/RELEASE-GATES.md` until physical or external evidence exists.

## Handling of the R0 BOM

R0 BOM rows formerly marked `HOLD` are now marked `SUPERSEDED`. That does
not mean the underlying parts became acceptable. It means the R0 production
program is closed as rejected; the old hold reasons remain recorded in the
notes for audit. Do not treat a zero count of open R0 production gates as
approval to build.

## Prototype safety rule

No new Ocean R0 build is recommended. If an existing board is ever evaluated
for engineering comparison, do not connect a charge source or battery charge
path unless a competent electrical engineer has approved the pack protection,
temperature protection, charge current, thermal path, and test procedure for
that exact experiment.
