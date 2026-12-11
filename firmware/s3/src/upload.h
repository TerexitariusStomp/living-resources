// SPDX-License-Identifier: AGPL-3.0-or-later
/* Edge upload chain: validated telemetry records ride a small RAM ring
 * and are POSTed in batches when Wi-Fi credentials exist and a network
 * is reachable. The U5 SD card is the authoritative store — this copy is
 * transport-only and openly lossy: power loss costs at most the unsent
 * ring, never the science record. That trade eliminates flash wear and
 * filesystem complexity for a copy that exists to be ephemeral. */
#ifndef ECOCELL_S3_UPLOAD_H
#define ECOCELL_S3_UPLOAD_H

#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>

/* Push one validated record (kind+len+payload frame body). Oldest records
 * drop silently when the ring fills — loss is the design, the SD copy is
 * authoritative. */
void upload_ring_push(uint8_t kind, const uint8_t *payload, uint16_t len);

size_t upload_ring_count(void);

/* Attempt one upload cycle: connect Wi-Fi with provisioned credentials,
 * POST the ring contents as a binary batch, drop sent records only on a
 * 2xx response. Never blocks longer than the internal timeouts; safe to
 * call every main-loop minute — it no-ops fast when unprovisioned or
 * empty. Returns true when something was delivered. */
bool upload_cycle(const char *ssid, const char *pass, const char *url);

#endif
