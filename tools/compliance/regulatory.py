# SPDX-License-Identifier: AGPL-3.0-or-later
"""Shared EcoCell v3 regulatory-profile validation.

This is the host-side reference implementation used by provisioning and tests.
Production firmware must enforce the same semantics before enabling RF TX.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RadioBand:
    name: str
    min_hz: int
    max_hz: int
    max_power_dbm: float
    requires_dwell: bool = False
    requires_lbt: bool = False

    def allows_frequency(self, hz: int) -> bool:
        return self.min_hz <= hz <= self.max_hz


@dataclass(frozen=True)
class RegulatoryProfile:
    profile_id: str
    market: str
    hardware_sku: str
    wifi_country: str
    lora_band: RadioBand
    lora_mode: str
    bandwidth_hz: int
    spreading_factor: int
    channels: tuple[int, ...]
    antenna_id: str
    antenna_gain_dbi: float | None
    firmware_image: str
    allowed: bool = True
    notes: str = ""

    @classmethod
    def load(cls, path: str | Path) -> "RegulatoryProfile":
        raw = json.loads(Path(path).read_text())
        band = RadioBand(**raw["lora_band"])
        raw = dict(raw)
        raw["lora_band"] = band
        raw["channels"] = tuple(raw["channels"])
        return cls(**raw)

    def validate(self) -> list[str]:
        errors: list[str] = []
        if not self.allowed:
            errors.append("profile is not sale-enabled")
        errors.extend(self.validate_radio_parameters())
        return errors

    def validate_radio_parameters(self) -> list[str]:
        """Validate RF parameter consistency without asserting sale approval."""
        errors: list[str] = []
        if self.hardware_sku != "RAK3172-T-9-SM-NI":
            errors.append(
                f"unsupported v3.2 RAK hardware SKU: {self.hardware_sku}"
            )
        if not self.antenna_id or self.antenna_id.startswith("unselected"):
            errors.append("antenna identity is required")
        if self.antenna_gain_dbi is None:
            errors.append("antenna gain is required")
        elif self.antenna_gain_dbi > 6.0:
            errors.append("antenna gain exceeds conservative integration limit")
        if self.firmware_image != "RAK3172-T_latest":
            errors.append("RAK3172-T hardware must run RAK3172-T_latest RUI3 firmware")
        if not self.channels:
            errors.append("at least one channel is required")
        for hz in self.channels:
            if not self.lora_band.allows_frequency(hz):
                errors.append(f"channel outside {self.lora_band.name}: {hz}")
        if self.market == "US" and self.lora_mode == "raw-fixed-125k":
            errors.append("arbitrary fixed-channel 125 kHz P2P is blocked in the US profile")
        if self.lora_mode == "us-dts-500k-sf8":
            if self.bandwidth_hz != 500_000 or self.spreading_factor != 8:
                errors.append("US DTS profile must be 500 kHz / SF8")
            if len(self.channels) > 8:
                errors.append("US DTS profile supports at most the documented 8-channel plan")
        if self.lora_band.requires_dwell and self.lora_mode == "fixed-channel":
            errors.append("dwell-limited market cannot use fixed-channel mode")
        return errors


def assert_profile(path: str | Path) -> RegulatoryProfile:
    profile = RegulatoryProfile.load(path)
    errors = profile.validate()
    if errors:
        raise ValueError("; ".join(errors))
    return profile
