# SPDX-License-Identifier: AGPL-3.0-or-later
"""Flash adapter plans for EcoCell v3 manufacturing.

The command adapter builds auditable flash commands but only executes when the
operator explicitly passes execute=True. Tests use the dry-run adapter.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FlashStep:
    target: str
    command: tuple[str, ...]


class FlashAdapter:
    name = "base"

    def plan(self, u5_image: Path | None, s3_image: Path | None) -> list[FlashStep]:
        raise NotImplementedError

    def run(self, steps: list[FlashStep], execute: bool = False) -> list[str]:
        rendered = [" ".join(step.command) for step in steps]
        if not execute:
            return rendered
        for step in steps:
            subprocess.run(step.command, check=True)
        return rendered


class EspProvisionAdapter(FlashAdapter):
    name = "esp-openocd-esptool"

    def plan(self, u5_image: Path | None, s3_image: Path | None) -> list[FlashStep]:
        steps: list[FlashStep] = []
        if u5_image:
            steps.append(FlashStep("u5", (
                "openocd", "-f", "interface/stlink.cfg",
                "-f", "target/stm32u5x.cfg", "-c",
                f"program {u5_image} verify reset exit")))
        if s3_image:
            steps.append(FlashStep("s3", (
                "esptool.py", "--chip", "esp32s3", "write_flash",
                "0x0", str(s3_image))))
        return steps
