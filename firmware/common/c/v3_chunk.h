// SPDX-License-Identifier: AGPL-3.0-or-later
/* Chunked large-object transfer over wire v3. Each chunk frame payload:
 * [object_id u32][chunk_seq u16][chunk_count u16][total_len u32][data...].
 * Reassembly is bounds- and sequence-checked; objects are reassembled in
 * order, no out-of-order acceptance (keeps the UART protocol simple). */
#ifndef ECOCELL_V3_CHUNK_H
#define ECOCELL_V3_CHUNK_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define V3_CHUNK_HDR 12u
#define V3_CHUNK_MAX_OBJECT (1024u * 1024u)

typedef struct {
    uint32_t object_id;
    uint16_t next_seq;
    uint16_t chunk_count;
    uint32_t total_len;
    uint32_t received;
    bool active;
} v3_chunk_rx_t;

/* Encode one chunk header+data into out; returns total bytes or 0. */
size_t v3_chunk_encode(uint8_t *out, size_t cap, uint32_t object_id,
                       uint16_t seq, uint16_t count, uint32_t total_len,
                       const uint8_t *data, uint16_t data_len);

void v3_chunk_rx_reset(v3_chunk_rx_t *rx);
/* Feed one decoded chunk payload. Returns 1 when the object just completed,
 * 0 while incomplete, -1 on protocol violation (rx is reset). */
int v3_chunk_rx_feed(v3_chunk_rx_t *rx, const uint8_t *payload, size_t len,
                     uint8_t *dst, size_t dst_cap);

#endif
