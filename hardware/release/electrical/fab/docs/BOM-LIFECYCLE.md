<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# BOM lifecycle check — 2026-11 spot review (historical)


> **Ocean R0 disposition:** rejected for production and superseded by v3.
> This document is retained for historical/reference use only. It is not
> authorization to fabricate, assemble, charge, deploy, or sell Ocean R0.

Checked the risk-bearing line items against distributor/manufacturer
status for both boards. This is not a current stock report or production
approval; recheck all lifecycle, authorized-source, quantity, and lead-time
data at quote time. **Two real EOL findings** were recorded for the
acoustic lanes.

## ❌ Blocking: TDK InvenSense mic EOL (PCN-000772, issued 2026-01-15)

| Lane | Part | Status |
|---|---|---|
| Air mic (ocean board `U_MIC`) | ICS-43434 | **EOL** — LTB 2026-06-15 (NCNR; window closed), last ship 2027-01-15; stock figures in the original review are historical |
| Ultrasonic (`U_US` head spec) | ICS-40730 | **EOL** — same PCN; stock figures in the original review are historical |
| Land-node external mic | INMP441 module | legacy/EOL for years; survives on clone modules |

TDK's named alternates — **T5837 / T5838 / T5848** (MMICT583x) — are
PDM-output, not I2S. The previously suggested SPH0645LM4H-1 is also
listed obsolete. A current candidate, **SPH0655LM4H-1-8**, is active but
PDM-output (not I2S) and has different sensitivity/interface behavior.
It is not a drop-in for this routed board and requires a reviewed
firmware/acoustic ECO and first-article qualification.

1. **Traceable remaining stock buy:** the manufacturer LTB date
   (2026-06-15) has passed. Obtain a current authorized-source quote,
   date-code/traceability evidence, and quantity coverage before relying
   on ICS-43434 or ICS-40730 stock. Historical distributor counts are not
   evidence.
2. **Next board revision:** qualify a current PDM device such as
   SPH0655LM4H-1-8 or a TDK T583x part. This requires pin/function review,
   firmware PDM capture support, sensitivity/acoustic recalibration, and
   EMC/first-article tests. The current firmware's `MicCapture` configures
   I2S RX; it does not implement that PDM path.
3. Do not treat the obsolete SPH0645LM4H-1 as a lifecycle solution.

## ⚠ Watch

| Part | Status | Action |
|---|---|---|
| BME280 (land `U2`, ocean `U_ENV`) | No EOL found in the historical spot review; supply-fragile reports exist | BME688 is bus-compatible but not a package drop-in; it requires a new land pattern and sensor/firmware qualification. |
| BMP390 (`U_PRES`) | No EOL found in the historical spot review; 16-week lead reported then | Recheck current lead time at quote and order against the production schedule. |
| GL5528 (`U_LDR`) | Generic CdS photoresistor; exact manufacturer/source not identified | Verify cadmium content and applicable RoHS/REACH restrictions/exemptions for each target market, plus spectral response and tolerance. Do not approve the generic value as a purchasable MPN. |
| ESP32-S3-WROOM-1 | Active | — |
| XIAO ESP32-S3 | Active | consignment path already planned |

## Candidate package corrections (not production approvals)

| Ocean board item | Candidate selected | Evidence / remaining gate |
|---|---|---|
| 10 uF, 0603 group | Samsung CL10A106MO8NQNC, 16 V X5R | Higher voltage rating than the former 6.3 V part and same nominal package/value. Still HOLD until effective capacitance is checked at each rail using the current Samsung bias curve and reviewed circuit requirement. |
| C_LIN, 22 uF, 0603 | Samsung CL10A226MP8NUNE, 10 V X5R | Higher rating than the former 6.3 V part and same nominal package/value. Still HOLD until the effective capacitance at +5 V is checked against the regulator's requirement. |
| J_SD | Molex 104031-0811 | Molex product specification classifies this as SMT and lists lead-free reflow capability up to 260 °C / three cycles. CM must still approve the current land pattern, paste apertures, shell retention, and line profile. |

The Samsung MPNs above are candidate ratings, not authorized-source
availability claims. Their voltage-rating improvements do not prove that
their derated capacitance is sufficient in this circuit.

Manufacturer references used for the candidate review:

- Samsung 10 uF / 16 V: [CL10A106MO8NQNC data](https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL10A106MO8NQN).
- Samsung 22 uF / 10 V: [CL10A226MP8NUN data](https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL10A226MP8NUN).
- Molex 104031-0811: [part detail](https://www.molex.com/en-us/products/part-detail/1040310811) and [product specification PS-104031-001-001](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/104/104031/PS-104031-001-001.pdf).
- MT3608: [Aerosemi datasheet](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8907/MT3608.pdf). Its switch-current limit is not an output-current rating.
- SRR7045-220M: [Bourns SRR7045 datasheet](https://bourns.com/docs/product-datasheets/srr7045.pdf).
- TP4056-42-ESOP8: [Top Power TP4056 Rev 2.4 datasheet](https://www.toppwr.com/uploadfile/file/20240307/65e993d6379ea.pdf).
- SPH0655LM4H-1: [Syntiant Rev E-1 datasheet](https://pub-6bab7784affa4e918cecdeaf9b754429.r2.dev/syntiant.com/products/sensors/mems/SPH0655LM4H-1_Cornell_II_Datasheet_RevE-1.pdf).

## ✅ Clear (checked)

ADS1220, ADS8681, OPA333, MAX98357AETE+, TCA9535DBT, TPS22918DBVR,
AMS1117-3.3, TP4056, MT3608, 2N7002, AD7746 — no EOL finding in the
historical 2026-11 spot review. This does not replace a current,
quote-backed authorized-source check. GL5528 is excluded from this
"clear" list because its exact manufacturer and market-compliance status
are unresolved.

## What this check did NOT cover (still gating)

- Full quote-backed BOM: pricing/MOQ/lead-time per line from the
  assembler's sourcing desk — needed before a production PO.
- Second-source mapping for connectors/crystals/passives.
