// SPDX-License-Identifier: AGPL-3.0-or-later
/* SD spool over SDMMC1 (PC8-PC12, PD2) — raw-block checkpointed append. */
#ifndef ECOCELL_U5_SD_SPOOL_H
#define ECOCELL_U5_SD_SPOOL_H

#include <stdbool.h>
#include <stdint.h>

bool sd_spool_init(void);
bool sd_spool_present(void);
int  sd_spool_write(uint32_t block, const uint8_t *data, uint32_t blocks);
int  sd_spool_read(uint32_t block, uint8_t *data, uint32_t blocks);

#endif
