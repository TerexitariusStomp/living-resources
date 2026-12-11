// SPDX-License-Identifier: AGPL-3.0-or-later
/* Audio file spool: WAV files on the FAT card with GUANO metadata.
 * Layout /audio/YYYYMMDD/HHMMSS.wav per frame_schema.json. Open streams PCM
 * with placeholder header; close finalizes sizes and appends the 'guan'
 * chunk. Power-fail: unfinalized files still decode because readers honor
 * the data chunk up to EOF. */
#ifndef ECOCELL_U5_AUDIO_SPOOL_H
#define ECOCELL_U5_AUDIO_SPOOL_H

#include <stdbool.h>
#include <stdint.h>
#include "guano.h"

/* Filename builder — pure logic, host-testable. Writes
 * "audio/YYYYMMDD/HHMMSS.wav" style path into out (cap >= 32). */
bool audio_spool_path(char *out, uint8_t cap, uint32_t epoch_s);

bool audio_spool_open(uint32_t epoch_s, uint32_t sample_rate);
bool audio_spool_write(const int16_t *samples, uint32_t count);
bool audio_spool_close(const guano_meta_t *meta);
bool audio_spool_active(void);

#endif
