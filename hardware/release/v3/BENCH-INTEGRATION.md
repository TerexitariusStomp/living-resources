<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# EcoCell v3.2 bench integration — build once, deploy with no field assembly

Status: engineering work instruction for the operator's experimental units.
The design rule for this document: **everything that can be done at the bench
must be done at the bench**. The field procedure contains no tools, no
connectors, no opening of any enclosure, and no electrical work. A unit
leaves the bench sealed, powered, logging, and verified — it is not opened
again until its scheduled service/retrieval.

What can be outsourced so it arrives ready: enclosure machining (any machine
shop, from the released drawings — send `PENETRATION-LAYOUT-LAND.csv`, the
enclosure design docs, and the endcap/plate/sled CAD), battery pack assembly
(pack assembler builds SEL-BAT-1 to spec), cable assemblies (ordered
pre-crimped), and PCBA manufacture. What cannot be outsourced at experimental
scale: the validation steps below — they are how you find out whether the
unit you built is good. None of them need a lab; all are kitchen-table/
garage procedures.

## Stage A — PCBA bring-up (per board, ~1 hour plus tests)

Per `QUICKSTART.md` and `MANUFACTURING-TEST.md`: inspect, flash the
hash-pinned images, run the bench checks, disposition faults. Radio TX stays
disabled. Do not proceed with a board that fails anything.

## Stage B — land unit integration (per unit, one bench session)

1. **Measure before cutting.** Verify the Hammond insert pattern against the
   plate drawing; verify gland/plate clearance at the released P1/P2/P4
   coordinates; verify camera flex reach at P5. Only then drill — reamed,
   deburred, isopropyl-cleaned.
2. **Empty-box immersion test** with all hardware installed except
   electronics: glands, vent, bulkhead, blanking plug, bonded camera window.
   Closed box, 1 m / 30 min, tissue witness inside. Any moisture = rework
   before electronics ever go in. This test is the ingress verification —
   it replaces the field ever finding a leak.
3. **Install plate + PCBA + battery.** The stock commodity pack arrives
   with arbitrary pin order — execute the SEL-BAT-1 bench adaptation in
   full: meter pin-to-pin polarity and NTC resistance, depin/reorder the
   JST PH contacts to pin 1 = +, 2 = −, 3 = NTC if needed (lift the
   locking tang with a pin, no soldering), re-measure after reordering,
   and confirm NTC reads 8–12 kΩ at room temperature. A pack that fails
   any check is rejected — never connect an unverified pack. First charge
   is supervised on the bench — never first-charge on solar in the field.
4. **Antennas internal**: GNSS patch and 2.4 GHz FPC adhered inside the lid
   per SEL-RF-1 spacing; LoRa pigtail strain-relieved to the plate within
   40 mm of the bulkhead. Whip goes on last.
5. **Acoustic transfer test**: pink noise at 1 m, enclosed vs unenclosed
   reference board, > 6 dB loss in 1–8 kHz = fix the foam-ring seal before
   closing.
6. **Connect solar lead** (panel end stays coiled for packing), dress
   service loops, close per SEALING-PROCEDURE.md.
7. **Bench verification — the substitute for field interaction**: confirm
   the unit is alive *before* sealing it inside the closed system: current
   draw in the expected envelope, `ECV3LOG.BIN` growing on the SD card
   across at least one hour of the 60-second sample loop, timestamps
   incrementing, charge indicator behavior correct. Record everything in
   the unit traveler. After sealing there is no way to check health without
   radio firmware, which does not exist yet — this bench record is the only
   health evidence until the first service.

Ship/carry-out state: sealed enclosure, whip installed, solar panel and
cable coiled in the same bag, bracket hardware in the bag, desiccant pouch
inside the enclosure, deployment-log QR/serial card in the bag.

## Stage C — water unit integration (per unit, several days including cures)

1. **Measure the pipe bore**, recalculate cap OD/grooves, machine caps and
   sled (or receive them from the machine shop and measure them yourself).
2. **Sacrificial potting qualification** (SEL-WET-1) — pot a cable sample
   in a scrap bore, cure 7 days, 50 N pull test, then proof the sample cap.
   Do this before potting any production penetration; the cure week is dead
   time, so start it the day parts arrive.
3. **Pressure-proof the empty shell** per ENCLOSURE-WATER-DESIGN §7: 4.5 bar
   / 60 min with witness paper, first with the temporary test screw, then
   again with the permanent SEL-WET-2 service plug installed. If you have
   no pressure pot: vacuum-decay bench screen plus an instrumented shallow
   test deployment — the same document's fallback.
4. **Pot the production penetrations**: hydrophone cable in P1, jacketed
   dummy in P2, cure fully, re-proof.
5. **Install sled + PCBA + battery**, full SEL-BAT-1 pinout/NTC adaptation first, same
   bench verification as the land unit (log growth, current envelope,
   traveler record).
6. **Retrieval harness**: polyester rope cradle constrictor-hitched around
   the tube body with whipped ends — zero metal, zero hardware, corrosion
   immune. The retrieval line attaches to the cradle, never to the caps.
   Deployment is shore-tethered or diver-placed per the site plan;
   consistent with the project minimum-disruption rule there is no mooring
   anchor design — the housing rests on the bottom and the tether is the
   recovery path.
7. Final: 10-minute 2-bar screening proof with electronics installed and
   logging before the unit is declared deployable.

Ship/carry-out state: sealed pressure vessel with harness and retrieval
line coiled and attached, hydrophone head protected in a padded wrap,
witness/test records in the traveler.

## Stage D — pre-deployment bench checklist (both variants, 15 minutes)

- [ ] traveler complete: board serial, firmware hashes, bench measurements
- [ ] battery charged on the bench to service level, charge behavior normal
- [ ] SD card freshly formatted FAT32, logging confirmed across power cycle
- [ ] enclosure closed per torque pattern, witness marks applied
- [ ] autonomy estimate recorded from measured bench draw — this sets the
      service/retrieval interval honestly (unmeasured until first articles;
      do not assume a number)
- [ ] deployment log prepared: serial, site, date, consent scope, photo slots

## What is deliberately NOT in the field procedure

- no battery connection or charging — done at bench
- no cable glands, connectors, or sealing — done at bench
- no provisioning or configuration — the engineering firmware has none;
  production provisioning does not exist yet
- no power switch — there is deliberately no switch penetration; the unit
  runs continuously from bench activation to service retrieval
- no health verification — impossible on a sealed logger without radio
  firmware; the bench record plus honest autonomy interval is the mitigation

## Honest residual risk

A unit that dies after deployment gives no signal — you find out at
retrieval. With radio/uplink firmware unfinished, the first deployments are
leap-of-faith logging runs bounded by the bench-measured autonomy. Keep
early deployments short (days, not months) and treat each retrieval as a
validation data point.

## Bench provisioning (firmware)

The S3 NVS provisioning blob is generated by `tools/firmware/prov_gen.py`
— run it at the bench with operator credentials; generated artifacts are
local-only, never committed. The script prints the nvs_partition_gen and
esptool commands. LoRaWAN OTAA keys go to the RAK session join call the
same way. Provisioning is an engineering-bench act, never a field one.
