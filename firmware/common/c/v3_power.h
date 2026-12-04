/* SPDX-License-Identifier: AGPL-3.0-or-later */
#ifndef ECOCCELL_V3_POWER_H
#define ECOCCELL_V3_POWER_H

#include <stdbool.h>
#include <stdint.h>

typedef enum {
    V3_PWR_FAULT = 0,
    V3_PWR_BATTERY_ONLY,
    V3_PWR_INPUT_ONLY,
    V3_PWR_INPUT_AND_CHARGE,
    V3_PWR_LOW_BATTERY_SAVE
} v3_power_mode_t;

typedef struct {
    uint16_t input_mv;
    uint16_t battery_mv;
    int16_t battery_temp_c10;
    bool battery_present;
    bool protection_cutoff;
    bool charge_terminated;
} v3_power_input_t;

bool v3_battery_safe(const v3_power_input_t *in);
bool v3_charge_allowed(const v3_power_input_t *in);
v3_power_mode_t v3_power_select(const v3_power_input_t *in);
const char *v3_power_mode_name(v3_power_mode_t mode);

#endif
