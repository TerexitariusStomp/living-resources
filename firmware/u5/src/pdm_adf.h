// SPDX-License-Identifier: AGPL-3.0-or-later
/* T5837 PDM mic via ADF1: PE9=CCK0 clock out, PE10=SDI0 data in (AF3). */
#ifndef ECOCELL_U5_PDM_ADF_H
#define ECOCELL_U5_PDM_ADF_H

#include <stdbool.h>
#include <stdint.h>

bool pdm_adf_init(void);
bool pdm_adf_start(void);
bool pdm_adf_read(int32_t *sample, uint32_t to_ms);
void pdm_adf_stop(void);

#endif
