// SPDX-License-Identifier: AGPL-3.0-or-later
/* Image spool: camera JPEGs on the FAT card in /img/YYYYMMDD/HHMMSS.jpg,
 * mirroring the audio layout so the same chronological ordering and the
 * same capacity sweep rules apply. JPEGs are written whole after validated
 * in-order reassembly — no partial files by design. */
#ifndef ECOCELL_U5_IMG_SPOOL_H
#define ECOCELL_U5_IMG_SPOOL_H

#include <stdbool.h>
#include <stdint.h>

/* Pure logic, host-testable: build "img/YYYYMMDD/HHMMSS.jpg" (cap >= 28). */
bool img_spool_path(char *out, uint8_t cap, uint32_t epoch_s);

bool img_spool_write(uint32_t epoch_s, const uint8_t *jpeg, uint32_t len);

#endif
