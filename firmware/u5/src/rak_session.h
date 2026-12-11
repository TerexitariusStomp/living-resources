// SPDX-License-Identifier: AGPL-3.0-or-later
/* RAK3172 P2P health-beacon session. The rail is power-gated: the radio
 * boots for a beacon window and is switched off after, because an idle
 * RAK costs milliamps the power budget cannot afford and an hourly
 * one-second boot is cheap. This is the engineering-validation bearer —
 * it removes silent field failure for bench/flight-rehearsal range, it
 * is not the production uplink: LoRaWAN with provisioned OTAA keys and
 * a real network lands in the provisioning phase, and nothing here
 * asserts compliance coverage. */
#ifndef ECOCELL_U5_RAK_SESSION_H
#define ECOCELL_U5_RAK_SESSION_H

#include <stdbool.h>
#include <stdint.h>

/* One beacon cycle: rail on, boot wait, configure on first use, send,
 * rail off — including on every failure path. Returns true only when the
 * module acknowledged the send. Beacon payload should be the v3 frame;
 * 240-byte hex limit applies to the payload half. */
bool rak_session_beacon(const uint8_t *payload, uint16_t len);

/* Frame a telemetry record as [kind][lenLE][payload][crc16LE] — the
 * wire-v2 layout the S3 link already validates — and beacon it. */
bool rak_session_beacon_record(uint8_t kind, const uint8_t *payload,
                               uint16_t len);

#endif
