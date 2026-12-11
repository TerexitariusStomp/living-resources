<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# EcoCell v3.2 consumer repairability standard

Status: design policy, frozen for the engineering candidate. Goal: **every
part that can plausibly fail or wear out is replaceable by an everyday
consumer** — no soldering, no potting repair, no adhesive surgery, no
specialized tools. Where physics forbids component-level repair (you cannot
un-pot epoxy), the design rule is **cheap modular replacement**: the
permanent process is confined inside a low-cost module that swaps as a unit
with hand tools.

## Consumer assumptions

- tools: Phillips screwdriver, small adjustable wrench, tweezers,
  multimeter (~$10 class), needle/pin for connector depinning
- skills: can follow a photo procedure; no soldering, no crimping beyond
  depin/reseat of JST PH contacts, no adhesive mixing
- environment: kitchen table, dry, no power tools required

## Replacement tiers (every failure-plausible part)

| part | failure mode | consumer action | spare cost |
|---|---|---|---|
| microSD card | wear, corruption | eject, insert spare; reformat not needed — firmware requires preformatted FAT32 but never formats | ~$15–25 |
| battery pack | aging, damage | unplug JST PH, plug spare after the SEL-BAT-1 meter check; **dispose of damaged lithium, never repair** | ~$17–21 |
| solar panel | glass breakage, cable damage | unscrew gland nut, unplug JST PH 2-pos, reverse to install | ~$15–25 |
| LoRa whip antenna | impact, weathering | unscrew SMA finger-tight, screw on spare | ~$5–10 |
| GNSS / 2.4 GHz patch | adhesive fatigue | peel, clean, stick spare — adhesive pads are the consumable, not the fault | ~$3–8 |
| acoustic vent (GORE) | clogging, damage | peel sticker, stick spare; designed consumable | ~$2 |
| camera window | scratching, impact | unscrew retention bezel, swap disc + O-ring, retighten — see revision in SEL-CAM-1 | ~$3 |
| enclosure gasket | compression set, nick | pull out of groove, press in spare, no tools | ~$3–5 |
| PCBA | electronic failure | 4 nylon screws + connector unplugging; the board is the module — component-level repair is explicitly NOT a consumer task | ~$30–60 |
| water wet-cap assembly | any wet-side failure (cable, potting joint, hydrophone head) | unthread cap from tube, thread on spare assembly — the potting lives inside a cheap module **by design**; repairing potting is forbidden | ~$15–30 |
| water dry cap + service plug | O-ring damage, thread damage | unthread, replace cap or plug; O-rings are commodity FKM | ~$10–20 |
| hydrophone head | acoustic failure, cable chafe | part of wet-cap assembly — same swap | incl. above |
| tether rope | UV/chafe | retie constrictor hitch — rope is consumable by design | ~$2 |
| pole bracket / fasteners | corrosion, loss | hand tools, commodity 316 hardware | ~$5 |

## Design rules binding on future revisions

1. **No permanent process may cross a module boundary.** Potting,
   structural adhesive, and heat-staking are allowed only inside a module
   whose full replacement cost is under $35 and whose swap needs only the
   consumer tool set.
2. **Every electrical interface a consumer touches is a connector.** No
   solder joints in the service path — the existing JST/U.FL/FPC choices
   already comply.
3. **Consumables are honest.** Gaskets, adhesive pads, vents, rope: priced
   into the spares kit, documented as wear items with inspection intervals.
4. **Lithium cells are never repaired.** Damage = dispose per local
   battery rules. This overrides repairability — safety first, always.
5. **PCBA is the repair floor.** Component-level board repair requires
   rework skills and is a bench/professional act; the consumer unit is the
   whole board. The spares list (connectors, sensors) in the order guide
   exists for the operator-as-builder, not the consumer.

## Spares kit recommendation (per deployment batch)

One spare wet-cap assembly per water node, one spare gasket + vent set per
land node, two SD cards per node, one spare battery per two nodes, one
spare whip antenna per site. Total consumer spares cost is small against
the cost of a retrieval trip — which is the real economics of the policy.
