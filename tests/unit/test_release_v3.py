# SPDX-License-Identifier: AGPL-3.0-or-later
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.compliance.check_release_v3 import check_release
from tools.provision.adapters import EspProvisionAdapter

ROOT = Path(__file__).resolve().parents[2]


class ReleaseV3Tests(unittest.TestCase):
    def test_release_package_boundary(self):
        self.assertEqual(check_release(), [])

    def test_flash_adapter_is_dry_run_safe(self):
        adapter = EspProvisionAdapter()
        steps = adapter.plan(Path("/tmp/u5.bin"), Path("/tmp/s3.bin"))
        self.assertEqual([s.target for s in steps], ["u5", "s3"])
        rendered = adapter.run(steps, execute=False)
        self.assertIn("openocd", rendered[0])
        self.assertIn("esptool.py", rendered[1])

    def test_provisioning_refuses_the_unapproved_candidate(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "unit.json"
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "tools/provision/provision.py"),
                    "--profile", str(ROOT / "firmware/common/profiles/us-dts.json"),
                    "--serial", "TEST-001",
                    "--hardware-rev", "v3.2-engineering-candidate",
                    "--u5-hash", "0" * 64,
                    "--s3-hash", "0" * 64,
                    "--out", str(output),
                ],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("provisioning blocked", result.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
