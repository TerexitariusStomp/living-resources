# EcoCell v3.2 engineering bring-up

**Not a customer quick start.** No land or water field unit is released.
Provisioning, QR identity, factory self-test, production credentials, and
customer radio configuration are not implemented or validated. Do not deploy,
submerge, connect a field battery/solar panel, record people, or enable radio
transmission using this candidate.

For an authorized engineering first article only:

1. Confirm the board, BOM/CPL, fabrication ZIP, and firmware hashes match
   `ENGINEERING-ORDER-PACKAGE.md`; open a serialized traveler.
2. Inspect the bare PCBA and record lot, serial, orientation, photographs,
   and any defects before applying power.
3. Follow `MANUFACTURING-TEST.md`: use the specified current-limited bench
   supply for initial checks. Do not connect a battery until the input path
   has passed its documented checks.
4. Flash only the hash-pinned engineering images under the bench traveler.
   Do not provision production credentials. Keep the radio disabled.
5. Run each functional check only with appropriate instruments and record
   actual measurements, instrument IDs, and pass/fail disposition. Do not
   substitute assumed limits for missing approved limits.
6. On abnormal current, heating, smell, unexpected RF, or data corruption,
   remove power, quarantine the article, and record the fault before rework.
7. Do not proceed to enclosure mules until PCBA bring-up and fault
   disposition are complete. The water enclosure has no deployment approval.
