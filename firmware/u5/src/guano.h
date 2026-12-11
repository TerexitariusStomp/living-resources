// SPDX-License-Identifier: AGPL-3.0-or-later
/* GUANO embedded WAV metadata writer (spec: github.com/riggsd/guano-spec).
 * UTF-8 key: value lines in a RIFF 'guano' chunk. Implementation is ours;
 * no upstream code is copied. Fields follow the production spec plus the
 * Wildlife Acoustics namespace conventions. */
#ifndef ECOCELL_U5_GUANO_H
#define ECOCELL_U5_GUANO_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef struct {
    char node_id[25];      /* zero-padded ascii, deployment identity */
    char make[32];
    char model[32];
    char firmware[32];
    uint32_t epoch_s;      /* UTC start time; 0 = unknown (field omitted) */
    uint16_t epoch_ms;
    int32_t lat_e7;        /* both zero = position omitted */
    int32_t lon_e7;
    int16_t temp_c100;     /* INT16_MIN = omitted */
    uint16_t gain_x10;     /* fixed documented gain, units of 0.1x linear */
    uint32_t sample_rate;
    uint8_t clock_source;  /* recorded as note for precision science */
} guano_meta_t;

/* Serialize the GUANO chunk body (without RIFF header). Returns bytes
 * written or 0 on invalid input/capacity. Deterministic field order. */
size_t guano_write(const guano_meta_t *meta, char *out, size_t cap);

#endif
