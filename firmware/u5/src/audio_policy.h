// SPDX-License-Identifier: AGPL-3.0-or-later
/* Science-aligned audio recording policy (pure logic, host-tested).
 *
 * Defaults follow the UK/NERC ecoacoustics good-practice guidelines:
 * 1-minute files every 5 minutes across the full 24 h cycle, plus
 * adaptive dawn/dusk bio-windows where density increases, plus acoustic
 * activity triggering that extends recording while biologically active.
 * Triggering is energy/band activity only — never classification. */
#ifndef ECOCELL_U5_AUDIO_POLICY_H
#define ECOCELL_U5_AUDIO_POLICY_H

#include <stdbool.h>
#include <stdint.h>

typedef enum {
    AUDIO_MODE_OFF = 0,
    AUDIO_MODE_INTERVAL,   /* science default: duty-cycled */
    AUDIO_MODE_CONTINUOUS,
} audio_mode_t;

typedef struct {
    audio_mode_t mode;
    uint16_t file_len_s;       /* 60 per guidelines */
    uint16_t interval_s;       /* 300 per guidelines (1 min on, 4 off) */
    uint16_t bio_file_len_s;   /* inside bio-windows */
    uint16_t bio_interval_s;
    uint16_t dawn_start_min;   /* minutes-of-day window, e.g. 270..600 */
    uint16_t dawn_end_min;
    uint16_t dusk_start_min;
    uint16_t dusk_end_min;
    uint16_t activity_threshold_x100; /* short/long energy ratio x100 */
    uint8_t activity_extend_s; /* keep recording this long after trigger */
    bool activity_trigger_enabled;
} audio_policy_t;

/* science-aligned defaults */
audio_policy_t audio_policy_defaults(void);

/* Bio-window membership uses minutes-of-day; overnight windows wrap. */
bool audio_in_bio_window(const audio_policy_t *p, uint16_t minute_of_day);

/* Decide whether a recording should be open at this instant.
 * minute_of_day: 0..1439 from disciplined clock (use local mean time).
 * second_in_cycle: seconds since midnight / window-independent. */
bool audio_should_record(const audio_policy_t *p, uint16_t minute_of_day,
                         uint32_t second_of_day);

/* Acoustic activity detector: short-window energy vs long-window baseline.
 * energy_x100 is the ratio short/long scaled by 100. Returns true when the
 * ratio exceeds threshold — recording extends activity_extend_s. Stateless
 * decision; state (extension timer) is tracked by the caller. */
bool audio_activity_triggered(const audio_policy_t *p, uint16_t energy_x100);

#endif
