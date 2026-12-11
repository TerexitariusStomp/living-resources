# v3 enclosure requirements

**Requirements draft — no enclosure variant is validated or approved for
production, sale, or field deployment.** Calculations and part selections in
the land/water design documents are not proof-test evidence.

## Environmental

- target: IP67-class ingress protection for the land node
- wet-side components use separate sealed/potted assemblies; the enclosure is not the hydrophone pressure boundary
- UV-stabilized materials, drain path, and insect/debris protection
- acoustic path must remain calibrated after membrane/port selection
- camera window must not create unacceptable glare, fogging, or optical distortion
- operating/storage temperature ranges must match selected cell, enclosure, and sensor heads

## RF/mechanical

- approved antenna pair only; no arbitrary antenna substitutions
- maintain antenna placement/ground clearances required by the final approved ESP32-S3 and RAK radio integration; current bare-S3/RAK-NI engineering assumptions are not approval evidence
- bulkhead RF path strain-relieved and marked with antenna ID
- cable bend radius and gland compression verified
- pogo programming access occurs before final enclosure closure only; no customer-facing debug opening is required

## Battery/service

- battery mechanically restrained and insulated
- pack replacement possible through the documented service path without opening potted wet-side assemblies
- polarity/keying prevents reversed or unapproved packs
- battery label includes chemistry, voltage, capacity, warnings, and recycling instructions
