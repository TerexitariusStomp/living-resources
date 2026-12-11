// SPDX-License-Identifier: AGPL-3.0-or-later
#include "wav.h"

#include <string.h>

static void put16(uint8_t *o, uint16_t v) { o[0] = (uint8_t)v; o[1] = (uint8_t)(v >> 8); }
static void put32(uint8_t *o, uint32_t v) { put16(o, (uint16_t)v); put16(o + 2, (uint16_t)(v >> 16)); }

bool wav_header_encode(uint8_t out[WAV_HEADER_BYTES], const wav_fmt_t *fmt,
                       uint32_t data_bytes)
{
    if (!out || !fmt || !fmt->sample_rate || fmt->sample_rate > 384000u ||
        (fmt->channels != 1u && fmt->channels != 2u) ||
        fmt->bits_per_sample != 16u) {
        return false;
    }
    memset(out, 0, WAV_HEADER_BYTES);
    memcpy(out, "RIFF", 4);
    memcpy(out + 8, "WAVE", 4);
    memcpy(out + 12, "fmt ", 4);
    put32(out + 16, 16);          /* fmt chunk size */
    put16(out + 20, 1);           /* PCM */
    put16(out + 22, fmt->channels);
    put32(out + 24, fmt->sample_rate);
    uint16_t block = (uint16_t)(fmt->channels * 2u);
    put32(out + 28, fmt->sample_rate * block);
    put16(out + 32, block);
    put16(out + 34, 16);
    memcpy(out + 36, "data", 4);
    wav_finalize_patch(out, data_bytes);
    return true;
}

void wav_finalize_patch(uint8_t hdr[WAV_HEADER_BYTES], uint32_t data_bytes)
{
    put32(hdr + 4, 36u + data_bytes);   /* RIFF size = 36 + data */
    put32(hdr + 40, data_bytes);
}

bool wav_header_valid(const uint8_t hdr[WAV_HEADER_BYTES])
{
    if (!hdr) { return false; }
    if (memcmp(hdr, "RIFF", 4) || memcmp(hdr + 8, "WAVE", 4) ||
        memcmp(hdr + 12, "fmt ", 4) || memcmp(hdr + 36, "data", 4)) {
        return false;
    }
    uint16_t format = (uint16_t)(hdr[20] | (hdr[21] << 8));
    uint16_t bits = (uint16_t)(hdr[34] | (hdr[35] << 8));
    uint32_t rate = (uint32_t)hdr[24] | ((uint32_t)hdr[25] << 8) |
                    ((uint32_t)hdr[26] << 16) | ((uint32_t)hdr[27] << 24);
    uint32_t data_size = (uint32_t)hdr[40] | ((uint32_t)hdr[41] << 8) |
                         ((uint32_t)hdr[42] << 16) | ((uint32_t)hdr[43] << 24);
    uint32_t riff_size = (uint32_t)hdr[4] | ((uint32_t)hdr[5] << 8) |
                         ((uint32_t)hdr[6] << 16) | ((uint32_t)hdr[7] << 24);
    return format == 1u && bits == 16u && rate >= 8000u && rate <= 384000u &&
           riff_size == 36u + data_size;
}

size_t wav_guano_chunk_encode(uint8_t *out, size_t cap, const char *body,
                              size_t body_len)
{
    /* RIFF sub-chunk ID 'guan' per the GUANO 1.0 specification. Writers may
     * append it at file end — the layout this firmware uses, so recording
     * streams without buffering and the metadata is finalized at close. */
    if (!out || !body || !body_len || body_len > 4096u ||
        cap < 8u + body_len + 1u) {
        return 0;
    }
    memcpy(out, "guan", 4);
    put32(out + 4, (uint32_t)body_len);
    memcpy(out + 8, body, body_len);
    size_t total = 8u + body_len;
    if (body_len & 1u) {
        out[total] = 0; /* RIFF pad byte for odd-sized chunks */
        total++;
    }
    return total;
}
