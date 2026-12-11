# EcoCell Ocean — Production Test & Calibration Plan


> **Ocean R0 disposition:** rejected for production and superseded by v3.
> This document is retained for historical/reference use only. It is not
> authorization to fabricate, assemble, charge, deploy, or sell Ocean R0.

Run order per serialized unit. Record every result on the unit traveler
(`UNIT-TRAVELER.md`); a unit that fails any step is quarantined, not
reworked past two attempts.

## 1. Incoming inspection

- Visual: soldermask, silkscreen, hole registration vs fab drawing.
- Continuity: 100% netlist compare (flying-probe or ICT fixture) against
  `electrical/ecocell-ocean.net` — no opens, no shorts.
- Unpowered impedance: VIN–GND ≥ 1 kΩ; +3V3–GND ≥ 200 Ω; VBAT–GND ≥ 100 Ω.

## 2. Bring-up

1. Leave `J_PWR` disconnected. Feed the battery rail at `J_BAT` from a
   current-limited battery emulator within the selected cell's specified
   voltage range. Start at a low current limit, inspect for abnormal draw,
   and record the measured baseline; no validated quiescent-current limit
   has been established yet.
2. Verify `VBAT`, boosted `+5V`, and `+3V3` against the selected components'
   operating ranges before connecting external loads.
3. **HARD STOP: do not test or use onboard charging yet.** TP4056 pin 8
   (`CE`) is routed to charger `VIN`/`VCC`, and the reference TEMP ECO now
   provides a 3-pin pack-NTC input, 4.75k/44.2k divider, and reduced
   `R_PROG=5.6 kΩ` (about 0.196 A nominal). These are unvalidated reference
   corrections, not approval. Do not charge until the acceptance measurements
   in `electrical/ECO-TP4056-TEMP.md`, independent review, pack validation,
   charger copper/regulator review, and thermal limits are complete.
4. Program `firmware/node/main.py` image using UART0 through `J_DEBUG` and
   the BOOT0/EN service fixture in `electrical/BRING-UP.md`; record image
   SHA-256 and tool versions on the traveler.
5. Verify boot: serial banner, RTC/PPS lock, watchdog armed.

## 3. Functional test

| Test | Stimulus | Pass criterion |
|---|---|---|
| GPS/PPS | sky or simulator | PPS lock ≤ 120 s, NMEA sane |
| I2C bus | — | BME280 + expander respond at expected addresses |
| Light (BH1750/LDR) | covered/uncovered | lux delta > 10× |
| PM (SPS30) | ambient | pm2_5 in sane range, CRC clean |
| Air mic (I2S) | 1 kHz tone @ SPL ref | recorded level within ±3 dB of fixture ref |
| Hydrophone front end | bench transducer | AFE output present, gain step measurable |
| Ultrasonic emit | scope on EMIT_SIG | 40 kHz burst present ONLY with consent token; absent without (`ConsentRequired` path verified) |
| SD spool | — | AUD1 frames persist, ack-before-delete honored |
| LoRa uplink | fixture gateway | DET1 frame received, RSSI logged |
| Power gating | toggle EN_* rails | each peripheral rail switches and comes back; no required capability silently lost |

## 4. Calibration (per unit, stored on traveler)

- Battery divider: measure VBAT vs reported, store correction.
- Hydrophone channel gain: record AFE gain code used at fixture level.
- Mic SPL offset: store dB offset at 1 kHz ref.

### Water-evidence heads (per probe serial, bench — never field-fudged)

Calibration lives on the EZO circuit itself; the traveler stores the
procedure record + probe serial, and the edge records each record's
calibration SAID (see `docs/ENV-HEADS.md`).

- **EZO-pH:** 2-point at pH 4/7 (mid first, then low), verify slope on
  pH 10 buffer; log buffer lot + temp.
- **EZO-ORP:** single-point quinhydrone or 225 mV ref solution; log
  reference potential + temp.
- **EZO-DO:** dry-zero then air-saturated water (or 100% air cal per
  probe sheet); log method + barometric pressure.
- **Turbidity:** 3-point NTU curve (0 / mid / high formazin or
  OEM standard) → store the head's raw→NTU curve id at the edge;
  node ships raw/mv only.
- **Anemometer:** log head model + pulses-per-rev constant used by the
  edge converter; bench spin check vs handheld reference.
- **H2S (if fitted):** bump-test against calibration gas; log gas lot,
  concentration, and response — indicative lane, flagged as such.
- **SPE cassette custody:** every cassette swap produces a
  `tools/edge/spe_manifest.py` chain event; the manifest file hash is
  recorded on this unit's deployment record — collection evidence, not
  a node measurement.

## 5. Environmental qualification

- Thermal soak −10…+50 °C: boot + uplink pass at endpoints.
- Pressure/leak qualification: follow `PRESSURE-SPEC.md` on the actual
  assembled hull and penetrators. The 0.4 MPa working / 0.6 MPa proof
  values are engineering targets, not validated ratings; do not deploy
  until each required pressure and leak test is recorded on the traveler.

## 6. Emission duty audit

With a consent token present, drive the emit lane for 60 s and confirm
from the log that on-time never exceeds the declared duty cap and every
emission produced a receipt entry. Without a token, confirm refusal is
logged.
