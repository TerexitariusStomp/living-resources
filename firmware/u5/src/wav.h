// SPDX-License-Identifier: AGPL-3.0-or-later
/* WAV (RIFF) writer logic — pure header/finalization arithmetic, host-tested.
 * Supports 16-bit PCM mono with an embedded 'guano' metadata chunk.
 * Power-fail safety: the header is written with placeholder sizes at open
 * and finalized at close; a power-failed file is still playable because
 * readers use the data-chunk size, which we finalize incrementally. */
#ifndef ECOCELL_U5_WAV_H
#define ECOCELL_U5_WAV_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define WAV_HEADER_BYTES 44u

typedef struct {
    uint32_t sample_rate;
    uint16_t channels;
    uint16_t bits_per_sample;
} wav_fmt_t;

/* Write the 44-byte canonical PCM header. data_bytes may be 0 at open;
 * wav_finalize_patch computes the corrected fields at close. */
bool wav_header_encode(uint8_t out[WAV_HEADER_BYTES], const wav_fmt_t *fmt,
                       uint32_t data_bytes);

/* Validate a header a decoder would accept: correct magic, PCM mono/stereo
 * 16-bit, sane rate, consistent sizes. */
bool wav_header_valid(const uint8_t hdr[WAV_HEADER_BYTES]);

/* RIFF chunk writer for the guano block: returns bytes written
 * (8-byte chunk header + body + pad byte if odd), 0 on error. */
size_t wav_guano_chunk_encode(uint8_t *out, size_t cap, const char *body,
                              size_t body_len);

/* Finalize patch values: given total data bytes, compute the two size
 * fields (riff size at offset 4, data size at offset 40) and any trailing
 * chunk offsets when extra chunks precede data — caller layout dependent,
 * so this helper covers the canonical no-extra-chunks case. */
void wav_finalize_patch(uint8_t hdr[WAV_HEADER_BYTES], uint32_t data_bytes);

#endif
