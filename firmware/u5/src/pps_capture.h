// SPDX-License-Identifier: AGPL-3.0-or-later
/* 1PPS input-capture glue: TIM2_CH1 on PA0 timestamps the GNSS pulse edge
 * against a 1 MHz free-running timer (1 us resolution, unsigned-wrap-safe
 * across the 71-minute rollover because the core re-anchors every second).
 * The integer-second association uses the classic NMEA marriage: the pulse
 * following an RMC fix timestamped T opens second T+1. Integer seconds are
 * independently disciplined through the RTC path, so a rare off-by-one in
 * the association degrades absolute phase, never date correctness — and is
 * a documented first-article oscilloscope check, not a silent assumption. */
#ifndef ECOCELL_U5_PPS_CAPTURE_H
#define ECOCELL_U5_PPS_CAPTURE_H

#include <stdbool.h>
#include <stdint.h>
#include "pps_core.h"

bool pps_capture_init(void);

/* Feed the discipline core when a fresh capture and a fresh RMC epoch
 * coexist. rmc_epoch is the most recent valid RMC UTC second together with
 * its age in milliseconds; association only happens when the age is under
 * 2 s, otherwise the capture is dropped rather than mis-associated. */
void pps_capture_service(pps_discipline_t *d, uint32_t rmc_epoch,
                         uint32_t rmc_age_ms);

/* Current best disciplined time. Returns false when unsynced. */
bool pps_capture_now(const pps_discipline_t *d, uint32_t *epoch_s,
                     uint16_t *epoch_ms);

#endif
