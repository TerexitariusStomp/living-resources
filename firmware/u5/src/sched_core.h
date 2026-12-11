// SPDX-License-Identifier: AGPL-3.0-or-later
/* Power-scheduler pure logic (host-tested): given the activity windows of
 * each duty-cycled domain, compute the next wake instant. The HAL glue
 * programs the RTC alarm from this output. All times are seconds-of-day
 * plus a day-rollover flag; absolute epoch conversion is the caller's. */
#ifndef ECOCELL_U5_SCHED_CORE_H
#define ECOCELL_U5_SCHED_CORE_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint32_t env_next_s;     /* next env sample time (s-of-day) */
    uint32_t audio_next_s;   /* next audio window start */
    uint32_t health_next_s;  /* next health/uplink beacon */
    uint32_t gnss_next_s;    /* next GNSS fix attempt */
} sched_windows_t;

/* Returns the earliest pending wake time in seconds-of-day. If everything
 * is past `now`, results wrap to tomorrow and *wraps is set true.
 * Disabled domains use UINT32_MAX. */
uint32_t sched_next_wake(const sched_windows_t *w, uint32_t now_s,
                         bool *wraps);

/* Advance a repeating window: given a scheduled time <= now, compute the
 * next occurrence at interval_s after it that is strictly in the future. */
uint32_t sched_advance(uint32_t scheduled_s, uint32_t now_s,
                       uint32_t interval_s);

#endif
