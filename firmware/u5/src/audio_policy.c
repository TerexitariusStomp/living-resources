// SPDX-License-Identifier: AGPL-3.0-or-later
#include "audio_policy.h"

audio_policy_t audio_policy_defaults(void)
{
    audio_policy_t p = {
        .mode = AUDIO_MODE_INTERVAL,
        .file_len_s = 60,
        .interval_s = 300,
        .bio_file_len_s = 60,
        .bio_interval_s = 180,
        .dawn_start_min = 270,  /* 04:30 — dawn chorus window default */
        .dawn_end_min = 600,    /* 10:00 */
        .dusk_start_min = 1020, /* 17:00 */
        .dusk_end_min = 1200,   /* 20:00 */
        .activity_threshold_x100 = 300, /* 3x short/long energy ratio */
        .activity_extend_s = 30,
        .activity_trigger_enabled = true,
    };
    return p;
}

static bool in_window(uint16_t start, uint16_t end, uint16_t minute)
{
    if (minute > 1439u) { return false; }
    if (start == end) { return false; }
    if (start < end) { return minute >= start && minute < end; }
    return minute >= start || minute < end; /* overnight wrap */
}

bool audio_in_bio_window(const audio_policy_t *p, uint16_t minute_of_day)
{
    if (!p) { return false; }
    return in_window(p->dawn_start_min, p->dawn_end_min, minute_of_day) ||
           in_window(p->dusk_start_min, p->dusk_end_min, minute_of_day);
}

bool audio_should_record(const audio_policy_t *p, uint16_t minute_of_day,
                         uint32_t second_of_day)
{
    if (!p || p->mode == AUDIO_MODE_OFF || second_of_day >= 86400u ||
        !p->file_len_s || !p->interval_s || p->file_len_s > p->interval_s) {
        return false;
    }
    if (p->mode == AUDIO_MODE_CONTINUOUS) { return true; }
    uint16_t len = p->file_len_s;
    uint16_t cycle = p->interval_s;
    if (audio_in_bio_window(p, minute_of_day) && p->bio_interval_s) {
        len = p->bio_file_len_s;
        cycle = p->bio_interval_s;
        if (!len || len > cycle) { return false; }
    }
    return (second_of_day % cycle) < len;
}

bool audio_activity_triggered(const audio_policy_t *p, uint16_t energy_x100)
{
    if (!p || !p->activity_trigger_enabled) { return false; }
    return energy_x100 >= p->activity_threshold_x100;
}
