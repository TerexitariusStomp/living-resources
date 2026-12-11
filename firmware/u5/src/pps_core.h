// SPDX-License-Identifier: AGPL-3.0-or-later
/* 1PPS time-discipline arithmetic (pure logic, host-tested). The HAL glue
 * feeds timer-capture values; this core estimates clock drift and converts
 * capture timestamps to disciplined epoch time. */
#ifndef ECOCELL_U5_PPS_CORE_H
#define ECOCELL_U5_PPS_CORE_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint32_t epoch_s_at_sync; /* UTC integer second of the last PPS edge */
    uint32_t tick_at_sync;    /* free-running timer ticks at that edge */
    int32_t drift_ppb;        /* estimated tick rate error, parts per billion */
    uint32_t tick_hz;         /* nominal timer frequency */
    bool synced;
} pps_discipline_t;

/* Update at each PPS edge. tick is the captured timer value; epoch_s is the
 * GNSS-reported UTC second for that edge. First call establishes sync;
 * subsequent calls refine the drift estimate. */
void pps_update(pps_discipline_t *d, uint32_t tick, uint32_t epoch_s);

/* Convert a current tick count to epoch time. Returns false when unsynced.
 * epoch_ms is the millisecond part derived from tick position within the
 * current second, corrected by drift. */
bool pps_to_epoch(const pps_discipline_t *d, uint32_t tick,
                  uint32_t *epoch_s, uint16_t *epoch_ms);

#endif
