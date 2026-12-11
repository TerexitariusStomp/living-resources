// SPDX-License-Identifier: AGPL-3.0-or-later
/* FAT32 append-only telemetry log over SDMMC1 (PC8-PC12, PD2). */
#ifndef ECOCELL_U5_SD_SPOOL_H
#define ECOCELL_U5_SD_SPOOL_H

#include <stdbool.h>
#include <stdint.h>
#include "ff.h"

FATFS *sd_spool_fs(void);

bool sd_spool_init(void);
bool sd_spool_present(void);
int  sd_spool_append(uint8_t kind, const uint8_t *payload, uint16_t length);

#endif
