# living-resources

A living sensing commons: cheap, passive, **universal** field nodes relay
multimodal ecological detections over Reticulum to a Playnet edge, where
readings become witnessed receipts and receipts become credit for the
ecology that produced them.

License: AGPL-3.0-or-later.

## The node

One board, every lane's electronics populated (~$35–45 BOM):

camera (OV2640) · air mic (INMP441, 48 kHz/16-bit) · env
(BME280/BH1750/PIR) · hydrophone front-end · ultrasonic MEMS (20–100 kHz)
· C4D contactless front-end · 40 kHz emit transducer · microSD · Reticulum
(WiFi/LoRa/satellite)

A node's role is software + which head is in the environment — never a
different product. See `spec/living-resources.md`.

## The rules that make it a commons

- Every ecological subject is an agent with a human guardian and
  **voice 0** — it earns, it never speaks.
- `sense`/`fleet` lanes admit on **evidence** (a SAID on the lane's gate).
- `emit`/`cast`/`store` admit on **joint guardian+operator consent** —
  bio-write and cloud-write are decisions, not defaults.
- `hop`/`compute`/`engineered` refuse outright — consent is not evidence.
- Every refusal is a structured value; every emission is logged and
  receipted.

## EcoCell v3 hardware program — current status

The concrete dual-MCU field node (STM32U575 + ESP32-S3, GNSS-disciplined
ms-class time, science-scheduled acoustic recording, PIR camera-trap
bursts, capacity-managed storage, LoRa/LoRaWAN seams, edge Wi-Fi upload)
lives under `hardware/release/v3/` and `firmware/{u5,s3,common}/`.

Honest state: the firmware is compile-verified and host-tested but has
**never run on silicon** — first-article PCBAs are being ordered for bench
validation. The hardware is order-ready experimental engineering, not a
product: 26 release gates remain open and nothing here is offered for
sale or deployment. See `hardware/release/v3/PRODUCTION-HARDENING-STATE.md`
for the exact truth of what is proven and what is not.

## Quickstart

```bash
make test                  # e2e under guile; static checks without it
make check-custom-budget   # the ≤5% first-party rule
```

E0 field validation (see `docs/EXPERIMENTS.md`): flash
`firmware/node/main.py` to a XIAO ESP32-S3 Sense, run the edge adapters
against the node's detection stream, score detections blinded.

## Layout

```
module/living/   specs · agents · sense-subject · attest · settlement · offers
adapters/        mic · camera · reticulum · weather   (thin seams; ML stays
                 Python-side)
firmware/node/   MicroPython universal node (incl. consent-gated EmitLane)
deploy/policies/ OPA: lane-gate.rego · consent.rego
spec/            the system spec
docs/            ARCHITECTURE (component map) · SCIENCE (claim table)
                 · EXPERIMENTS (E-gates) · ROADMAP · CONNECTOME
                 · EFFICIENCY · FUNDING (+ funding/ app drafts)
tests/e2e/       sensing-cell · refused-lanes · write-lanes
tools/edge/      classify.py (edge ML seam) · rns_edge.py (LXMF daemon)
tools/e0/        score.py (blinded field-validation scorer)
tools/e5/        relay_check.py (E5 hop-graduation harness)
```

## Non-interference

Passive by default: nothing attaches to an organism, nothing enters soil,
no anchor moorings, no flash or IR. Emission exists — it is a lane the
commons can ride — and it rides only on recorded joint consent, at
duty-cycled minimum power, with every burst on the ledger.
