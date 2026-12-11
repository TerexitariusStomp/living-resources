// SPDX-License-Identifier: AGPL-3.0-or-later
#include "v3_chunk.h"

static void put16(uint8_t *o, uint16_t v) { o[0] = (uint8_t)v; o[1] = (uint8_t)(v >> 8); }
static void put32(uint8_t *o, uint32_t v) { put16(o, (uint16_t)v); put16(o + 2, (uint16_t)(v >> 16)); }
static uint16_t get16(const uint8_t *d) { return (uint16_t)d[0] | ((uint16_t)d[1] << 8); }
static uint32_t get32(const uint8_t *d) { return (uint32_t)get16(d) | ((uint32_t)get16(d + 2) << 16); }

size_t v3_chunk_encode(uint8_t *out, size_t cap, uint32_t object_id,
                       uint16_t seq, uint16_t count, uint32_t total_len,
                       const uint8_t *data, uint16_t data_len)
{
    if (!out || !count || seq >= count || !total_len ||
        total_len > V3_CHUNK_MAX_OBJECT ||
        (data_len && !data) || cap < (size_t)V3_CHUNK_HDR + data_len) {
        return 0;
    }
    put32(out, object_id);
    put16(out + 4, seq);
    put16(out + 6, count);
    put32(out + 8, total_len);
    for (uint16_t i = 0; i < data_len; i++) { out[V3_CHUNK_HDR + i] = data[i]; }
    return (size_t)V3_CHUNK_HDR + data_len;
}

void v3_chunk_rx_reset(v3_chunk_rx_t *rx)
{
    if (rx) { *rx = (v3_chunk_rx_t){0}; }
}

int v3_chunk_rx_feed(v3_chunk_rx_t *rx, const uint8_t *p, size_t len,
                     uint8_t *dst, size_t dst_cap)
{
    if (!rx || !p || len < V3_CHUNK_HDR || !dst) { return -1; }
    uint32_t oid = get32(p);
    uint16_t seq = get16(p + 4);
    uint16_t count = get16(p + 6);
    uint32_t total = get32(p + 8);
    size_t data_len = len - V3_CHUNK_HDR;
    if (!count || seq >= count || !total || total > V3_CHUNK_MAX_OBJECT ||
        total > dst_cap) {
        v3_chunk_rx_reset(rx);
        return -1;
    }
    if (!rx->active) {
        if (seq != 0) { return -1; } /* mid-object join: drop silently */
        rx->object_id = oid;
        rx->chunk_count = count;
        rx->total_len = total;
        rx->next_seq = 0;
        rx->received = 0;
        rx->active = true;
    } else if (rx->object_id != oid || rx->chunk_count != count ||
               rx->total_len != total) {
        v3_chunk_rx_reset(rx);
        return -1;
    }
    if (seq != rx->next_seq) {
        v3_chunk_rx_reset(rx);
        return -1;
    }
    /* contiguous in-order layout: chunk sizes must be uniform except last */
    size_t per = (total + count - 1u) / count;
    size_t off = (size_t)seq * per;
    if (off + data_len > total) {
        v3_chunk_rx_reset(rx);
        return -1;
    }
    for (size_t i = 0; i < data_len; i++) { dst[off + i] = p[V3_CHUNK_HDR + i]; }
    rx->received += data_len;
    rx->next_seq++;
    if (rx->next_seq == rx->chunk_count) {
        int done = (rx->received == total) ? 1 : -1;
        v3_chunk_rx_reset(rx);
        return done;
    }
    return 0;
}
