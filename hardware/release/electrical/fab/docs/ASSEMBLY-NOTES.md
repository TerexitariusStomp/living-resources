<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# Assembly drawing — ecocell-ocean R0


> **Ocean R0 disposition:** rejected for production and superseded by v3.
> This document is retained for historical/reference use only. It is not
> authorization to fabricate, assemble, charge, deploy, or sell Ocean R0.

- `assy-top.svg` and `assy-bottom.svg` are generated from the current
  routed PCB by `tools/pcb/export_fab.py`; verify their orientation and
  reference readability against the actual assembly machine before use.
- Top-side SMT includes the ICs, LEDs, and Molex 104031-0811 microSD
  socket. Bottom-side SMT includes the 0603 passives and LDR.
- Polarity: follow pad-1 marks and the board silkscreen for ICs and LEDs.
  JST XH headers are keyed; unshrouded 2.54 mm pin headers are not.
- FID1–6 are bare copper fiducials outside the U_MCU antenna keepout.
  They are shown in the assembly drawings but excluded from the CPL because
  they are not mounted components.
- Through-hole: JST XH and 2.54 mm headers. The Molex 104031-0811 microSD
  socket is surface mount and Molex lists lead-free reflow capability up
  to 260 °C for three cycles. Confirm current paste apertures, shell
  retention, and profile with the assembler.
- TP4056-42-ESOP8 package fit and exposed-pad thermal connection remain
  first-article gates; see `electrical/PRODUCTION-READINESS.md`.
