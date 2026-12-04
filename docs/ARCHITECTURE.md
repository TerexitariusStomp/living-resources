<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# ARCHITECTURE — component-level map

The megaplan's backend, file by file. Every source file in the repo
appears here exactly once, mapped to its lane and its status. When a
file is added, this table is the diff-of-record.

## Lane vocabulary (the closed set)

Enforced identically in `module/living/offers.scm` (code) and
`deploy/policies/living/lane-gate.rego` (OPA mirror). Anything not
named is denied as `unknown-lane`. A refusal is a value, never silence.

| Lane | Gate | Requirement | Graduation path |
|---|---|---|---|
| `sense` | evidence | lane gate carries an evidence SAID + duty-cycle declared + reference-tone calibration | E0 |
| `fleet` | evidence | lane gate carries an evidence SAID | E0 |
| `emit` | consent | joint guardian + operator approval + consent credential SAID | consent, always |
| `cast` | consent | same joint consent | consent, always |
| `store` | consent | same joint consent | consent, always |
| `hop` | refused | none — refused outright; consent is not evidence | E5 is the research path |
| `compute` | refused | none — refused outright | E4/E6 run outside the organism lane (witness simulation) |
| `engineered` | refused | none — refused outright | none |
| `relay` | transport | the intent must name the `packet-said` it forwards — only content-addressed bundles move | built (rns_edge.py) |
| `federated` | provenance | the intent names its `source` network and upstream `source-id` — imports are labeled theirs, never our quorum | built (adapters/federated.scm) |

Write kinds bound what an admitted write may ask of a declared cell
(`cell-decl` → `write-kinds`; `#f` = any, back-compat):
`irrigate mist soundscape acoustic-playback water seed mow feed dose
gpio-feeder downlink vibrate light`.

## Status legend

`stub` → `built` → `e2e-tested` → `deployed` → `field-validated`.

Built or tested is not field-validated; *live* means a deployed
endpoint answers today. No cell in this doc or on the landing page may
claim a tier the artifact hasn't earned.

## Actor layer — `module/living/`

| File | Role | Status | Tests |
|---|---|---|---|
| `specs.scm` | record types + the Goblins/shim contract (`define-actor`, `bcom`, portraits) | built | all e2e suites |
| `agents.scm` | `^eco-agent` — the subject as an agent; guardian custody, voice-0; `*guardian-verify*` seam | built | sensing-cell |
| `sense-subject.scm` | `^sense-node` — one sense node per subject | built | sensing-cell |
| `attest.scm` | quorum of readings → one witnessed receipt | built | sensing-cell |
| `settlement.scm` | mutual credit for witnessed sensing — subjects earn through guardians | built | sensing-cell |
| `offers.scm` | the evidence gate + closed refusal vocabulary (`lane-refused`, `unknown-lane`, `evidence-required`, `consent-required`, `incomplete-declaration`, `subject-required`) | built | refused-lanes, write-lanes |
| `connectome.scm` | witness class — connectome verdicts as an *additive* third evidence leg; never manufactures detections | built | connectome-witness |

E2E suites: `tests/e2e/sensing-cell.scm` (full pipeline),
`refused-lanes.scm`, `write-lanes.scm` (consent-gated writes),
`connectome-witness.scm`, `federated.scm` (provenance lane + write
registry + webnode). 63/63 pass under bare Guile via the
`specs.scm` shim; real Goblins when `(goblins)` resolves.

## Adapters — `adapters/`

Thin parse-only seams — they never classify (the ≤5% custom rule).

| File | Seam | Head/lane |
|---|---|---|
| `mic.scm` | detection streams → readings | `sense` audio |
| `camera.scm` | photo detections → readings | `sense` visual |
| `sonar.scm` | Doppler canopy-motion frames → readings | `sense` canopy |
| `c4d.scm` | contactless biofilm conductivity frames → readings | `sense` biofilm (E3) |
| `weather.scm` | Open-Meteo context → readings | context on all heads |
| `reticulum.scm` | UDP socket + LXMF seam → edge | transport for `sense`/`fleet` |
| `connectome.scm` | LIF verdict JSONL → connectome-verdicts | witness leg |
| `federated.scm` | `<federated-record>` + `*federated-sources*` catalogue | `federated` lane |
| `birdweather.scm` … `inat.scm` | open API records → federated records (ObsPy/pyinaturalist/erddapy/dataretrieval at the edge) | `federated` reads |
| `purpleair.scm` … `goe.scm` | key-required / partnership stubs — `'no-source` until credentials land | `federated` reads |
| `opensprinkler.scm` … `reef-pi.scm` | admitted emit intents → device commands (farmbot-py etc. at the edge) | `emit`/`cast` writes |
| `ttn.scm` | TTN webhook uplinks → records; downlinks → LoRaWAN actuators | `federated` + backhaul |
| `webnode.scm` | browser session → cell-decl + `web-visitor` records | `federated` reads, `emit` writes |

## Firmware — `firmware/node/`

EcoCell universal node (MicroPython, XIAO ESP32-S3 class). Implemented:
I2S 48 kHz/16-bit capture → encrypted SD spool → LXMF uplink →
continuous capture/mesh polling (windowed sleep is opt-in); every lane's
electronics populated incl. consent-gated `EmitLane` (`ConsentRequired`
without a token). Uplink carriers: chunked UDP/AUD1 (WiFi path, built)
and `lxmf_node.py` — the single-MCU Reticulum mesh loop carrying tagged
records and bounded AUC1 clips until durable ACK.

| File | Role | Status |
|---|---|---|
| `main.py` | capture/spool/flush/emit/tasks + `Sps30`/`H2SReader`/`Bme280Env`/`Bh1750`/`_vbat_read`/`poll_env` + `_fit_env` (ENV1 ≤200 B shed) + `run_mesh()` dispatch | built — E0 pending |
| `lxmf_node.py` | µReticulum mesh loop: E32 UART config, LXMRouter, async capture/flush/tasks, `/sd/lxmf.json` provisioning | built — untested on hardware |

Vendored third-party (NOT first-party, excluded from the custom budget):
`third_party/uret/` — µReticulum (MIT) RNS/LXMF stack + Xtensa `.mpy`
crypto accelerators + `lora_boards.py`; `third_party/bme280/` —
robert-hh BME280 driver (MIT-style, Bosch compensation math). Deploy
copies both to the flash root beside `main.py`; see each `UPSTREAM`
file and `docs/RNODE-MESH.md`.

## Production firmware — `firmware/common/`, `firmware/u5/`, `firmware/s3/`

v3 sale architecture separates deterministic scientific capture (STM32U5)
from transport/provisioning (ESP32-S3-WROOM) and RAK3172-TE radio policy.
The U5 tree builds a real HAL image (needs arm-none-eabi-gcc +
STM32CubeU5); the S3 tree is an ESP-IDF project (needs IDF toolchain).
Both are still pre-bring-up drafts.

| File | Role | Status |
|---|---|---|
| `common/c/v3_regulatory.c` + `.h` | portable radio-profile/RAK3172 config validator shared by U5/S3 host tests | built — host-tested |
| `common/c/v3_power.c` + `.h` | input/battery/charge selection and battery-safety state logic | built — host-tested |
| `common/c/v3_frame.c` + `.h` | v3 frame metadata validation + CRC16 transport helper | built — host-tested |
| `u5/src/main.c` | U5 recorder state machine; real HAL bring-up path under `-DSTM32U575xx` | building |
| `u5/src/power_sense.c` + `.h` | ADC1 VBAT/IBUS sampling (PC4/PC5, INA180 scale) | building |
| `u5/src/uartx.c` + `.h` | shared polled-UART helper (pin mux, TX, line RX) | building |
| `u5/src/rak_uart.c` + `.h` | RAK3172-TE RUI3 AT bearer on USART1 (PA9/PA10) | building |
| `u5/src/gnss_lpuart.c` + `.h` | ATGM332D NMEA reader on LPUART1 (PG7/PG8) + GGA parse | building |
| `u5/src/env_i2c.c` + `.h` | I2C1 env head: SHT40/HP203B/BH1730 (PB8/PB9) | building |
| `u5/src/s3_link.c` + `.h` | U5→S3 framed link on USART2, v3_frame CRC16 | building |
| `u5/src/dbg_uart.c` + `.h` | USART3 debug console (PD8/PD9) | building |
| `u5/src/pdm_adf.c` + `.h` | T5837 PDM mic via ADF1 (PE9 CCK0 / PE10 SDI0) | building |
| `u5/src/sd_spool.c` + `.h` | SDMMC1 raw-block spool (PC8-12, PD2) | building |
| `u5/Makefile` | arm-none-eabi-gcc build → `build/ecocell-u5.elf/.bin/.hex` (uses STM32CubeU5 + GNU Arm toolchain under `~/.local/opt`) | building |
| `u5/platform/stm32u5xx_hal_conf.h` | HAL module selection for the v1 recorder image | building |
| `u5/platform/STM32U575ZGTx_FLASH.ld` | 1 MB flash / 768 KB SRAM link layout | building |
| `s3/CMakeLists.txt` + `s3/sdkconfig.defaults` | ESP-IDF project root (esp32s3, 8 MB flash) | building |
| `s3/main/CMakeLists.txt` + `s3/main/app_main.c` | IDF component wiring `s3_entry` into `app_main` | building |
| `s3/src/main.c` | S3 provisioning/transport state machine; RF blocked until profile/consent validate | stub |

## Policy mirrors — `deploy/policies/living/`

| File | Mirrors |
|---|---|
| `lane-gate.rego` | `offers.scm` — same closed vocabulary, same refusal reasons, auditable by OPA |
| `consent.rego` | emit consent: requires `emit_consent_said` |

## Edge tools — `tools/`

| File | Role |
|---|---|
| `edge/classify.py` | central audio annotation service — YAMNet ONNX/OpenSoundscape/BirdNET backends, separate acoustic/context scores, thresholded abstention → human-review JSONL |
| `edge/durable_ingest.py` | content-addressed ingest: chunk reassembly, hash verification, dedupe, fsynced receipts, ACK generation |
| `edge/udp_edge.py` | central WiFi UDP ingest daemon — audio + telemetry ACK server plus TSK1 downlink delivery |
| `edge/task_queue.py` | append-only operator task queue: named retry-until-RES1 delivery and live broadcast holds |
| `edge/rns_edge.py` | real RNS/LXMF edge daemon with durable-receipt replies and task delivery |
| `e0/score.py` | blinded E0 validation scorer — never shows which chunk was which during capture |
| `e5/relay_check.py` | E5 graduation harness — relays an encoded observation through every packed connectome, checks replay determinism (local + optional deployed-verifier legs) and input→output provenance digests, emits a SAIDed bundle. Honest bound: preserved wiring only; the refused `hop` lane is untouched |
| `connectome/lif.py` | deterministic Q24 LIF inference over packed int4 CSR connectomes; canonical input SAIDs |
| `connectome/bench.py` | evidenced efficiency vs dense/sparse machine baselines (measured, incl. unfavorable cells) |
| `compliance/regulatory.py` | shared v3 regulatory-profile parser/validator used by provisioning and tests |
| `compliance/check_market_matrix.py` | fails sale-enabled market rows missing approvals, evidence, local-rep, label, EPR, battery, importer, export, or owner fields |
| `compliance/check_release_v3.py` | validates the repository-side v3 release package boundary and keeps sale blocked pending physical evidence |
| `provision/adapters.py` | auditable OpenOCD/esptool flash-plan adapter; renders by default and executes only when explicitly requested |
| `provision/provision.py` | dry-run-safe v3 unit manifest + flash-plan generator; validates regulatory profile and records credential fingerprints without plaintext secrets |
| `../tests/unit/test_v3_regulatory.py` | unit checks for US DTS profile validation and blocked engineering/raw-SF12 profiles |
| `../tests/unit/test_market_matrix.py` | unit check that no incomplete market row is marked sale-enabled |
| `../tests/unit/test_release_v3.py` | release-package and flash-adapter dry-run checks |
| `../tests/unit/test_v3_firmware.c` | host-side checks for v3 radio profile, power selection, metadata, and CRC logic |
## Worker API — `workers/compute-api/`

Deployed: `connectome-compute-api.terexmaps.workers.dev`.

| File | Role |
|---|---|
| `src/lif.ts` | TypeScript port of `lif.py` — same packed int4 blobs, same Q24 fixed point, same digests. 930/930 bit-identical vs the Python runner (`test/diff.mjs`) |
| `src/blake2s.ts` | vendored unkeyed BLAKE2s-256 (RFC 7693) |
| `src/index.ts` | routes: `GET /` (the site) · `GET /info` · `GET /connectomes` · `POST /task` · `POST /verdict` (incl. `"all"`) · `POST /verify` · `GET /receipts` + `/receipts/{said}` (RECEIPTS KV ledger) · `POST /join` (WAITLIST KV waitlist) · `GET /federation` (allied-network status + live BirdWeather counts, 5-min cache) · `POST`/`GET /presence` (ephemeral listener count — hashed sessions, ~90 s in-memory window, approximate) |

## Frontend — `site/`

AstroWind (MIT) vendored at a pinned commit — `site/UPSTREAM` records
provenance. Custom code budget: **<5% of everything shipped**
(`tools/site/budget.py`); adopted dependencies do the rest.

| Path | Role |
|---|---|
| `src/data/lanes.json` | single source of truth for lane portrayal; `tools/site/lane_drift.py` fails CI if it diverges from `specs.scm`/`lane-gate.rego` |
| `src/data/tiers.json` + `src/utils/tiers.ts` | single source of truth for plain-language claim tiers ("Works today" · "Built — field test next" · …); `tierChip` emits chip markup |
| `src/data/cloud.json` | living-cloud-vs-conventional comparison rows, trajectory items, per-axis evidence, AI-organism anatomy/evolution copy (content, not code) |
| `src/components/living/` | the custom seam: `LaneTable` `TierLink` `PlantListen` `Board3D` `Globe` `ValueLoop` `OrganismMap` `JoinForm` `Console` |
| `src/pages/` | `/` the whole story — how it works, live demos, AI organism, cloud comparison, claim tiers + evidence · `/developers` API + live console · `/privacy` · `/credits` |
| `tools/site/readability.py` | Flesch-Kincaid gate: `/` must stay ≤ grade 7 (`make check-readability`); `/developers` gates only its plain intro |
| `public/packed/` `public/audio/` `public/img/` | connectome blobs · CC0 plant-sound clips (Dryad 10.5061/dryad.jwstqjqf7 via `tools/site/plant_audio.py`) · PD/CC0 imagery |

## Hardware tooling — `tools/pcb/`

| File | Role |
|---|---|
| `gen_carrier.py` | generates `hardware/pcb/ecocell-carrier.kicad_pcb` (100×80 mm) via pcbnew |
| `gen_node.py` | generates `hardware/pcb/ecocell-node.kicad_pcb` (100×100 mm integrated node) |
| `export_asm.py` / `export_node_assy.py` | BOM + pick-and-place (CPL) export for manufacturing |
| `gen_v3_sch.py` | generates the v3 logical schematic using verified KiCad pin numbering for U5/S3/RAK where available |
| `gen_v3_pcb.py` | generates the v3 net-assigned board placement for autorouting |
| `route_v3.py` | autoroutes the generated PCB via FreeRouting (DSN→SES→DRC-clean routed board) |

## Stubs / known gaps

| File | State |
|---|---|
| `lanes/c4d-reservoir.py` | `pass` placeholder — the v3 wild-consortium reservoir-compute research lane; not backend |
| `*guardian-verify*` (`agents.scm`) | checks a transparent placeholder tuple — real SAID signature verification lands at that seam |
| firmware LXMF uplink | `lxmf_node.py` built against vendored µReticulum — awaits hardware E0 |

## Coverage rule

Every `.scm` / `.py` / `.ts` source file appears above exactly once.
When files are added or statuses change, update this doc in the same
commit — drift between the gate vocabulary and public claims is a bug,
not a cosmetic issue.
