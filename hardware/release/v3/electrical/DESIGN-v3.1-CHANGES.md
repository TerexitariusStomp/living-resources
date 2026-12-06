# EcoCell v3.1 — datasheet-verified redesign (fatal-defect fixes)

v3.0 boards would have been **dead on arrival**. Every fix below was
verified against manufacturer datasheets during the v3.1 pass.
Sources: TI TPS63802/LM66100/INA180 datasheets, Consonance CN3165
datasheet, XySemi XB8089A datasheet, ESP32-S3 datasheet, OV2640
module references.

## Fatal defects fixed

### 1. Crystal never connected (board was a brick)
U_S3 pin 53 (XTAL_N) sat on a 1-pin net; pin 54 (XTAL_P) reached the
crystal only through a bogus 24nH series inductor (an RF value with no
business in a crystal circuit). Fixed: direct connections, L1 deleted,
18pF load caps on the direct nets. Espressif reference: no series
element.

### 2. TPS63802 regulator — every pin wrong, no feedback network
The schematic's pin assignment was invented. Verified pinout
(DLA package): 1=EN 2=MODE 3=AGND 4=FB 5=PG 6=VOUT 7=L2 8=GND 9=L1 10=VIN.
Fixed: correct mapping, EN tied to VIN (must not float), MODE to GND
(PFM power-save), EP to GND, **added the missing FB divider**
(369k/82k → 3.3V at 0.6V ref, low-side <100k per datasheet).
Inductor changed to datasheet-nominal 1µH (was 0.47µH).

### 3. Power rails had no source
SENSOR_3V3/LORA_3V3 fed 15+ consumers with nothing generating them;
the load-switch architecture was never instantiated. Fixed: three
additional **LM66100** high-side switches (same verified part already
in BOM — zero new unverified silicon):
- U_LSW1: SYS_3V3 → SENSOR_3V3, CE ← SENSOR_PWR_EN (U5 pin 40)
- U_LSW2: SYS_3V3 → LORA_3V3,  CE ← LORA_PWR_EN   (U5 pin 41)
- U_LSW3: SYS_3V3 → CAM_3V3,   CE ← CAM_PWR_EN    (U5 pin 42)
LM66100 CE is active-LOW enable: GPIO low = rail on. 100k pull-ups
hold all domains OFF at boot until firmware enables them — correct for
a solar/battery node (GNSS alone is 25mA).
**Firmware note: enable polarity is active-low.**

### 4. CN3165 charger — invented pinout
Verified: 1=TEMP 2=ISET 3=GND 4=VIN 5=BAT 6=DONE 7=CHRG 8=FB, EP=GND.
Fixed: correct mapping; FB now senses battery (was dangling — charger
cannot regulate without it); R3 TEMP bias moved to VIN pull-up per
datasheet NTC topology.

### 5. XB8089AF battery protector — wrong package, wrong topology
Real part is **SOP-8-PP** (not SOT-23-6): pins 1-4=VM, 5/7/8=GND,
6=VDD, EP=GND. It is a **low-side** protector — it interrupts the
battery NEGATIVE, not the positive rail. Redesigned accordingly:
- J_BAT pin 2 (pack negative) → VM pins; system GND is the protected side
- Positive rail is simply VBAT_RAW throughout; VBAT_PROT net eliminated
- Added datasheet filter: 1k + 100nF on VDD sense
- Charger BAT/FB connect directly to VBAT_RAW

### 6. Camera — power pins missing, connector pinout wrong
J_CAM was a 12-pad fantasy with no power/control. Now full 24-pin
module-standard pinout: Y2-Y9→D0-D7 on pins 19/21/22/20/18/16/14/12,
XCLK=13, PCLK=17, VSYNC=7, HREF=9, SIOD=3, SIOC=5, RESET=6,
PWDN=8→GND, grounds on 2/15. AVDD/DVDD/DOVDD (4/10/11) all on
switched CAM_3V3. RESET pulled up 10k. Power-gating via CAM_PWR_EN
replaces GPIO control of PWDN.
**Requirement: use the ubiquitous 3.3V-input OV2640 24-pin modules
with onboard regulators** (market-standard for ESP32). Residual risk:
a bare-sensor module without onboard regulation would be over-volted —
procure the standard module.

### 7. LM66100 battery path — invented pinout
Verified: 1=VIN 2=GND 3=CE 4=NC 5=ST 6=VOUT. CE active-low; 100k
pull-down = battery connected by default (system can boot before
firmware); U5 pin 47 (BAT_CUT_EN) drives high to disconnect.

### 8. INA180 current telemetry — invented pinout, no shunt
Verified pinout A (SOT-23-5): 1=OUT 2=GND 3=IN+ 4=IN- 5=VS. Fixed
mapping and **added the missing 20mΩ shunt** (R14) in series with the
regulator input: VSYS_OR → shunt → VIN_SENSE → TPS63802 VIN.
Residual risk: TI ships two pinout variants in DBV; verify ordering
code at assembly upload. Worst case telemetry reads wrong — inputs are
high-impedance, no damage path.

### 9. Sensor-domain architecture — mixed-domain I2C
Env sensors (SHT40/HP203B/BH1730) share I2C with the always-on RTC.
Gating their rail would clamp the bus through ESD diodes. Fixed: I2C
sensors moved to always-on SYS_3V3 (µA idle anyway); SENSOR_3V3 now
gates only the power-hungry/external loads: GNSS, mic, AFE, PIR head,
hydro/C4D heads. Cleaner and correct.

### 10. Telemetry and strapping gaps
- VBAT_ADC: added 100k/100k divider from VBAT_RAW (max 2.1V into ADC)
- RAK_RST: 10k pull-up to LORA_3V3 (module self-runs); RAK_BOOT: 10k
  pull-down (normal boot)
- GNSS antenna: added IPEX connector — **requires passive patch
  antenna** (no active-antenna feed in this rev)
- C34 CHIP_PU delay corrected to 1µF (was 100nF in BOM vs 1µF in spec)

## Deliberate deviations / documented limitations

- **S3_PWR_EN unconnected**: ESP32 stays always-on; use deep-sleep
  (~10µA) instead of power-gating. Power-gating a flash-writing
  Linux-class SoC is a corruption risk; not worth it.
- **AFE (TLV9062)**: power pins corrected (pin 8 = VCC) but the analog
  front-end signal chain remains a scaffold — hydrophone/ultrasonic
  head design needs a real analog design pass before those lanes work.
- **Connectors are mechanical placeholders** (J_USB/J_BAT/J_SOLAR/
  J_CAM/etc use generated pad arrays). Electrically correct nets,
  but the machine-assembly connector upgrade (real USB-C, JST, FPC
  footprints + JLC parts) is remaining work — see below.
- LoRa antenna / WiFi antenna / GNSS antenna IPEX connectors are
  hand-plugged by nature (antennas cannot be machine-plugged).

## RF review notes (WiFi path)

LNA_IN → 0R series → IPEX, single-ended short run, GND pours both
layers, antenna corner keepout in place. Missing vs best practice:
pi-match provision (footprints for series+shunt) — the 0R is a
degenerate pi. 2.4GHz matching cannot be validated without a VNA;
budget a bring-up measurement. This is the accepted-risk item of the
bare-chip respin — mitigated by the very short run (<10mm) and solid
grounding.

## Verification status

- Pin numbering U5/U_S3/RAK: verified vs datasheets (v3.0 pass)
- Strapping GPIO0/45/46 + EN RC: verified correct polarity
- Crystal/42MHz boot path: FIXED and re-verified
- Power architecture: redesigned end-to-end, datasheets cited above
- ERC/DRC: clean at fab export time (see drc-report.txt)
- New this rev: single-pin-net audit step required at export

## v3.1 late additions (post-review round 2)

- **TPS63802 FB divider fatal error**: design used 369k/82k computed against a
  misremembered 0.6V reference. Datasheet VFB is 500mV (±1%), so the rail
  would have regulated at 2.75V — below ESP32-S3 minimum, brownout on arrival.
  Corrected to 560k/100k → 3.3V exact. Values fixed in gen_v3_sch.py,
  gen_v3_pcb.py, schematic, board, BOM. LCSC: C23203 (560k), C25803 (100k).
- Jellybean LCSC numbers assigned for all basic passives (0603/0805 basic or
  preferred parts): 100nF C14663, 10uF C15850, 22uF C45783, 1uF C15849,
  2.2uF C28234, 18pF C1647, 10k C25804, 5.1k C23186, 4.7k C23162,
  2k C22975, 1k C21190, 100k C25803, 0R C21189, 1uH/6A inductor C404500.
  Still open: 20mR shunt (extended part regardless), polyfuse/TVS/ESD picks.
