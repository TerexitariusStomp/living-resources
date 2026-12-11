# EcoCell v3 — contract manufacturer RFQ package

Status: DRAFT — not ready to send and not an authorization to order. This is
the intended single-document scope a turnkey contract manufacturer can quote
against after the v3 engineering hold is lifted. The CM would consolidate all
procurement, machining, assembly, integration, and test behind one purchase
order, but no first-article, pilot, production, or field-deployment purchase
order is currently approved. Do not send this document or the referenced
artifacts to a CM until independent schematic/layout review, current-package
review, and commercial authorization are complete.

## 1. Scope of work

Turnkey production of two field-deployable unit types sharing one PCBA:

- **Land node** — PCBA integrated into modified Hammond 1554H2GY per
  ENCLOSURE-LAND-DESIGN.md, acceptance-tested per its §8
- **Submersible node** — PCBA integrated into pressure housing per
  ENCLOSURE-WATER-DESIGN.md, hydrostatic proof-tested per its §7

Quantities to quote (three tiers, each contingent on the previous):

| tier | qty | purpose |
|---|---|---|
| first article | 5 PCBA only | design validation (blocked until design/package review) |
| pilot | 10 land + 10 water complete units | field pilot + CM process validation |
| production | 100+ per unit type | deployment volume |

## 2. What the CM is responsible for

1. PCB fabrication + turnkey assembly per the released fab package
   (`ecocell-v3-fab.zip` gerbers/drill, BOM.csv, CPL.csv — jlcpcb-format,
   transferable to any CM; substitutions already resolved and documented in
   SUBSTITUTION-SURGERY.md)
2. procurement of all mechanical parts per KIT-BOM.csv and the two enclosure
   design docs — including the Hammond enclosures, glands, vents, antennas,
   FKM O-rings, PVC tube stock, acetal stock, approved battery packs with UN38.3/IEC62133 evidence
   required before production use, industrial microSD
3. machining: enclosure penetrations only from an approved, revision-
   controlled drawing; plate/sled/end-cap candidate STL meshes are supplied
   under `order-files/` with SCAD sources and a SHA-256 manifest. Quote should
   state mesh acceptance, achievable tolerances and any required CAD
   conversion. The candidate land penetration coordinates and cable-bored wet
   cap are not approved machining inputs.
4. integration assembly per SEALING-PROCEDURE.md + design-doc assembly gates
5. test + acceptance per unit:
   - PCBA: electrical acceptance per MANUFACTURING-TEST.md traveler
   - land unit: immersion screening (1 m / 30 min, witness dry) + acoustic
     pink-noise check per ENCLOSURE-LAND-DESIGN §8
   - water unit: hydrostatic proof 4.5 bar / 60 min, witness dry, per
     ENCLOSURE-WATER-DESIGN §7 — CM must have or subcontract a pressure-pot
     capability; say so explicitly in quote
6. serialization + manifest records per unit (firmware hashes, test results,
   antenna IDs, seal state) — format provided at kickoff
7. conformal coating: NOT applied to pilot units; quote as a production
   option with masking plan for connectors/vent/acoustic path

## 3. Environment and performance requirements the quote must acknowledge

- submersible deployment hypersaline (2× ocean salinity), warm, sulfide —
  the zero-exposed-metal exterior rule in ENCLOSURE-WATER-DESIGN §5 is a hard
  requirement, not a suggestion; any substitution needs our written approval
- depth rating 30 m with proof at 1.5×; the CM owns the per-unit proof test
- land unit IP67 minimum after modification, verified per-unit by immersion
  screening
- acoustic path construction (foam ring + membrane) is performance-critical —
  no substitution of vent/membrane/foam materials without sign-off

## 4. What we provide

- complete design package: this repo's hardware/release/v3/ tree —
  schematics, fab package, enclosure designs, CAD, procedures, test specs
- firmware images + provisioning flow at kickoff
- engineering contact for deviation decisions; response SLA 2 business days

## 5. Quote requirements

Respond with: per-tier pricing (NRE separated), lead times, machining
capability evidence (plastic CNC + pressure-test capability), quality-system
summary, and explicit confirmation of §3. Any part substitutions require
deviation approval BEFORE procurement — the BOM contains validated
substitutions already; further swaps re-open verification.

## 6. Sequencing constraint (non-negotiable)

The first-article PCBA batch precedes all integration work. CMs who propose
skipping validation are disqualified — the pilot tier starts only after
bench bring-up of first articles confirms the design. This protects both
parties: integration NRE spent on an unvalidated design is waste for
everyone. First articles may be fabricated by the CM (preferred — process
continuity) or by a board assembler using a freshly generated, reviewed
package. There is no existing verified order configuration to reuse. Current
first-article and mechanical-mule scope is summarized in
`../ENGINEERING-ORDER-PACKAGE.md`; it does not change the HOLD status above.

## 7. Candidate CM profile

Small-batch turnkey electromechanical integrators with: PCB assembly
management (or in-house SMT), plastic CNC machining, pressure-test or
environmental-test capability, and willingness to run 10-unit pilots.
Examples of the right shape (not endorsements — quote competitively):
regional turnkey CMs with electromechanical box-build lines; underwater-
equipment-adjacent shops are a plus for the submersible line.
