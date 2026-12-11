# EcoCell v3 product definition

**Target definition only — no customer product, sale SKU, or certified radio
configuration currently exists.** This document describes the intended product
boundary; it is not an offer, approval, or evidence record.

## Current implementation boundary

The current v3.2 firmware has one executable sensor path: the U5 samples
SHT40/HP203B/BH1730 and battery/power status on a 60-second loop, encodes
validity-tagged ENV/PWR records, appends them to `ECV3LOG.BIN` on a
preformatted FAT32 card, and then attempts CRC-protected UART forwarding to
the S3. The record clock is MCU uptime, not UTC.

That path is not a complete node: the S3 does not persist or uplink records;
the local log has no acknowledgement/deletion or capacity policy; records
lack provisioned node/calibration/consent metadata; and audio, camera, GNSS,
RAK, provisioning, secure update and consented emit paths are not integrated
into the v3.2 runtime. A stored record is not an ecological evidence receipt
or field-ready product. No sensor has been validated on a first article.

## Customer promise

A solar/battery field node that records multimodal environmental evidence, stores scientific data locally, and relays summaries/events over mesh or backhaul without requiring source-code changes.

## Intended customer kit — land node, not currently available

- assembled and tested EcoCell v3 PCBA from a future production-approved revision
- IP67-class enclosure and acoustic vent/gland system validated as a modified assembly
- approved LoRa antenna and pigtail/bulkhead path paired to the final certified radio design
- approved 2.4 GHz antenna configuration required by the final certified radio design
- approved field battery pack with protection and connectorized replacement path
- solar input cable/panel option
- formatted SD card
- mounting bracket and fasteners
- node identity label and QR provisioning sheet
- quick-start and field manual
- factory test/calibration/manifest record

## Shore/water add-on kit

- potted hydrophone and wet-side cable
- waterproof glands and strain reliefs
- depth/pressure transducer option
- C4D/CTD head interface kit
- wet-side deployment warning label

## Submersible deployment requirement (Salton Sea class)

Target environment: hypersaline (~2x ocean salinity), warm, sulfide-prone,
fouling — harsher than standard seawater for corrosion and salt-creep.
The node itself must support **fully submerged** deployment, not only
shore-mounted with wet sensor heads.

Hard constraints this imposes:

- RF silence while submerged is physics, not engineering: LoRa/2.4 GHz/GNSS
  do not propagate through conductive saline water beyond centimeters.
  A submerged node is a data logger unless cabled to a surface expression
  (buoy/float antenna). GNSS fixes are impossible underwater — position
  comes from deployment record or the surface end. The v3.2 water engineering
  baseline is a **retrieved logger**: no radio/GNSS claim while submerged,
  no live telemetry requirement, and no unqualified communication penetration
  through the pressure boundary. Surface-buoy and cabled-relay variants are
  out of scope until separately designed and reviewed.
- Corrosion strategy is the enclosure program, not the PCB program:
  no exposed metal underwater (crevice corrosion attacks even 316L in
  warm chloride water); acetal/HDPE/PVC pressure housing with double
  O-rings, or hard epoxy potting for unserviceable-but-immortal units.
  Every hull penetration is a leak path — minimize connectors through
  the hull; ideal is one gland or zero.
- Potting consequence: the air mic and barometric/ambient sensors cannot
  be potted over; a potted variant loses land sensors and relies on the
  hydrophone/C4D wet heads. Pressure-housing variants keep them.
- Conformal coating: yes for field units once validated; NO for first
  articles (blocks probing and rework during bring-up).
- Wet sensor heads need fouling/corrosion management appropriate to
  hypersaline deployment (copper-nickel or foul-release strategy).

The retrieved-logger choice is an engineering scope decision, not validation.
Pressure housing (serviceable) vs. potted (disposable) vs. hybrid remains
unresolved. The selected housing, wet-head interface, retrieval method, and
site procedure require physical fit, pressure, corrosion, and field testing
before any water deployment.

## Non-goals for first release

- no consumer cloud dependence
- no automatic recording of identifiable speech without documented consent scope
- no sale into unsupported markets
- no medical, safety-of-life, or regulated discharge-control use
