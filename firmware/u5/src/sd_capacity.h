// SPDX-License-Identifier: AGPL-3.0-or-later
/* SD capacity management: keep enough free space for continued recording
 * by deleting the oldest audio day-directories first. Never formats, never
 * repairs, never touches anything outside /audio. The day-directory layout
 * (audio/YYYYMMDD) sorts chronologically as plain strings, which makes the
 * victim choice a pure host-testable ordering decision. */
#ifndef ECOCELL_U5_SD_CAPACITY_H
#define ECOCELL_U5_SD_CAPACITY_H

#include <stdbool.h>
#include <stdint.h>

/* Pure logic: choose victim day-directories oldest-first until projected
 * free space reaches the watermark. day_kb[]/names[] are parallel arrays
 * of one entry per day-directory. Victim indices are written in deletion
 * order; returns the victim count, 0 when capacity is already sufficient
 * or nothing is deletable. Host-testable. */
uint8_t sd_capacity_pick_victims(uint32_t free_kb, uint32_t watermark_kb,
                                 const uint32_t day_kb[], uint8_t count,
                                 uint8_t victims[], uint8_t max_victims);

/* Target glue: ensure at least watermark free bytes before a recording
 * opens. Deletes oldest /audio/YYYYMMDD directories wholesale. Returns
 * false when capacity cannot be reached — the caller then skips opening
 * and records the skip, never risking a corrupt-by-fullness card. */
bool sd_capacity_ensure(uint32_t watermark_kb);

#endif
