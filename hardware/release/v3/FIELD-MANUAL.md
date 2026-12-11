<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# EcoCell v3.2 field procedure — minimal field work

Draft: experimental units only, operator use, not approved for customer
shipment or sale-enabled deployment. Every unit arrives at the site
bench-integrated, sealed, powered, and verified per `BENCH-INTEGRATION.md`.
There is no field assembly, no field electrical work, and no field
configuration. If a unit was not bench-verified, it does not go to the field.

## Land node — field procedure (target: under 15 minutes)

1. Clamp the pole bracket to the pole at mounting height, tilt ≥ 15° so the
   penetration face sheds water.
2. Hang the sealed enclosure on the bracket; torque the fasteners.
3. Mount the solar panel facing best-sky, uncoil the pre-connected lead,
   dress it with a downward drip loop; nothing to connect — it was mated at
   the bench.
4. Confirm the LoRa whip is vertical and ≥ 30 mm clear of metalwork and the
   solar cable.
5. Photograph the installation; record serial, site position, date,
   orientation, and consent scope in the deployment log.
6. Walk away. The node is already running.

There is nothing to switch on: the unit has been powered since bench
activation and runs its duty-cycled logging loop continuously.

## Water node — field procedure (target: under 15 minutes)

1. Uncoil the pre-attached retrieval line; confirm the rope cradle is seated
   on the tube body and the hydrophone head wrap removed.
2. Lower the unit to the bottom by the retrieval line (shore-tethered) or
   diver-place it per the site plan. Do not drop it — impact shock is the
   enemy of the O-ring seats and the potted penetrations.
3. Lay the hydrophone head free of the housing and sediment-facing surfaces
   per the site plan; do not tension the potted cable.
4. Secure the shore end of the tether above the waterline; no anchor
   moorings — the housing rests on the bottom.
5. Photograph/record: serial, position (shore-end GPS or deployment record —
   the node cannot know its position underwater), depth estimate, date,
   tether route, consent scope.
6. Walk away. Retrieval at the bench-set service interval is the only
   scheduled return.

## Service and retrieval (the only other field interaction)

- land: visual exterior inspection only — never open the enclosure in the
  field. If service is due, unmount the sealed unit and do everything at
  the bench.
- water: recover by the tether, do not open anything wet-side ever; the
  dry cap is opened at the bench after exterior rinse/dry.
- offload SD data before any service or RMA; record all firmware or
  configuration changes in the deployment log.
- do not replace antennas with unapproved parts; do not use damaged packs;
  do not open potted assemblies.

## Before any deployment (gate, unchanged)

The destination market, consent scope, and unit manifest checks still
apply. Current firmware is a local logger with no uplink: deployment
produces SD-card data recovered at retrieval, nothing live. Radio silence
while submerged is physics, and the radio firmware does not exist yet even
for the land node — plan data expectations accordingly.
