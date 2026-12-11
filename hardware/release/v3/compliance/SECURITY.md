# Security and connected-product file

**Status: NOT IMPLEMENTED / NOT APPROVED FOR RELEASE.** The current
engineering firmware is a bring-up skeleton. It does not implement the
launch controls below. Do not provision it with customer data, production
credentials, or sale-enabled radio profiles.

Required launch controls:

- unique per-unit credentials; no shared default password
- documented provisioning and credential-rotation flow
- signed firmware images and verified recovery/rollback
- protected debug interfaces or documented production disablement
- no telemetry or audio/image upload beyond the configured consent scope
- SBOM/HBOM and third-party license inventory
- vulnerability disclosure contact and patch policy
- published support period
- data-retention and deletion behavior documented

This file tracks evidence for UK PSTI, US connected-device expectations, EU RED cybersecurity trajectory, and EU CRA preparation. It is not a legal certification claim.

## Current evidence gap

- ESP32-S3 boot currently treats an NVS profile string as untrusted and keeps
  regulatory authorization false; there is no signed-profile verifier.
- Production credentials, encrypted provisioning, secure boot/flash
  encryption, signed OTA, rollback, and debug-lock evidence are absent.
- No complete firmware SBOM, vulnerability-disclosure contact, or approved
  support-period commitment is published.
- The release manifest therefore keeps sale disabled and has no approved
  radio profile. These controls require implementation, security review, and
  target-device verification before release.
