# SPDX-License-Identifier: AGPL-3.0-or-later
"""EcoCell v3 provisioning manifest generator.

Dry-run-safe by default: validates the regulatory profile, creates unique
credentials in memory, and writes a per-unit manifest. Flashing is delegated
to explicit future adapters; this tool never stores plaintext credentials.
"""

import argparse
import hashlib
import json
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.compliance.regulatory import assert_profile
from tools.compliance.fulfillment_preflight import check_fulfillment
from tools.provision.adapters import EspProvisionAdapter


V3_RELEASE = Path(__file__).resolve().parents[2] / "hardware/release/v3"


def credential_bundle() -> dict:
    password = secrets.token_urlsafe(18)
    key = secrets.token_bytes(32)
    return {
        "password_hash": hashlib.sha256(password.encode()).hexdigest(),
        "device_key_fingerprint": hashlib.sha256(key).hexdigest(),
        "password_preview": password[:4] + "…",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True, type=Path)
    ap.add_argument("--serial", required=True)
    ap.add_argument("--hardware-rev", required=True)
    ap.add_argument("--u5-hash", required=True)
    ap.add_argument("--s3-hash", required=True)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--u5-image", type=Path)
    ap.add_argument("--s3-image", type=Path)
    ap.add_argument("--flash-plan", type=Path)
    ap.add_argument("--execute", action="store_true",
                    help="execute adapter commands; default only writes/renders the plan")
    args = ap.parse_args()

    try:
        profile = assert_profile(args.profile)
    except ValueError as error:
        raise SystemExit(f"provisioning blocked: {error}") from error
    blockers = check_fulfillment(V3_RELEASE, profile.market)
    if blockers:
        raise SystemExit(
            "provisioning blocked by release controls: " + "; ".join(blockers)
        )
    creds = credential_bundle()
    manifest = {
        "schema": "ecocell-v3-unit-manifest/1",
        "serial": args.serial,
        "hardware_rev": args.hardware_rev,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "regulatory": profile.__dict__ | {"lora_band": profile.lora_band.__dict__},
        "firmware": {
            "u5_sha256": args.u5_hash,
            "s3_sha256": args.s3_hash,
            "rak_image": profile.firmware_image,
        },
        "security": creds,
        "tests": {"radio_profile_lock": "pending", "self_test": "pending", "power_path": "pending"},
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    adapter = EspProvisionAdapter()
    steps = adapter.plan(args.u5_image, args.s3_image)
    rendered = adapter.run(steps, execute=args.execute)
    flash_plan = {
        "schema": "ecocell-v3-flash-plan/1",
        "adapter": adapter.name,
        "execute": args.execute,
        "steps": [{"target": s.target, "command": " ".join(s.command)} for s in steps],
    }
    if args.flash_plan:
        args.flash_plan.parent.mkdir(parents=True, exist_ok=True)
        args.flash_plan.write_text(json.dumps(flash_plan, indent=2, sort_keys=True) + "\n")
        print(f"wrote {args.flash_plan}")
    for command in rendered:
        print(command)
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
