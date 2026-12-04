# EcoCell v3 data policy

Each frame uses `firmware/common/frame_schema.json` and must carry hardware/firmware revision, regulatory profile, antenna identity, calibration IDs, clock source, and consent scope.

Default behavior:

- scientific raw data stays on the local SD spool until uploaded/offloaded
- summaries/events may be relayed through mesh/backhaul
- camera/audio emission outside configured scope is consent-gated or refused
- federated/imported records remain labeled with provenance
- deletion/export tools must preserve evidence integrity and auditability
