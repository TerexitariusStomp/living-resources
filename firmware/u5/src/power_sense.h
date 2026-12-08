// SPDX-License-Identifier: AGPL-3.0-or-later
/* ADC1 battery/power-path sampling (PC4 VBAT, PC5 IBUS) for the U5 recorder. */
#ifndef ECOCCELL_U5_POWER_SENSE_H
#define ECOCCELL_U5_POWER_SENSE_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint16_t vbat_mv;
    int16_t ibus_ma;
    uint16_t die_temp_c10;
    bool charge_active;
    bool power_good;
    bool light_int_asserted;
    bool protection_cutoff;
    bool s3_keep_awake;
} u5_power_sample_t;

bool u5_power_sense_init(void);
bool u5_power_sense_sample(u5_power_sample_t *s);

#endif
