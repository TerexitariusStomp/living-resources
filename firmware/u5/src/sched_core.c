// SPDX-License-Identifier: AGPL-3.0-or-later
#include "sched_core.h"

uint32_t sched_next_wake(const sched_windows_t *w, uint32_t now_s, bool *wraps)
{
    if (!w) { return UINT32_MAX; }
    uint32_t best = UINT32_MAX;
    const uint32_t cand[4] = { w->env_next_s, w->audio_next_s,
                               w->health_next_s, w->gnss_next_s };
    for (int i = 0; i < 4; i++) {
        if (cand[i] == UINT32_MAX) { continue; }
        uint32_t t = cand[i];
        if (t <= now_s) { t = sched_advance(t, now_s, 1u); }
        if (t < best) { best = t; }
    }
    if (best == UINT32_MAX) { return best; }
    if (wraps) { *wraps = best >= 86400u; }
    if (best >= 86400u) { best -= 86400u; }
    return best;
}

uint32_t sched_advance(uint32_t scheduled_s, uint32_t now_s, uint32_t interval_s)
{
    if (!interval_s || scheduled_s == UINT32_MAX) { return UINT32_MAX; }
    uint32_t t = scheduled_s;
    /* guard against pathological loops: intervals are >= 1s and now is
     * bounded by a day, so iteration count is at most 86400. */
    while (t <= now_s) { t += interval_s; }
    return t;
}
