/* SPDX-License-Identifier: AGPL-3.0-or-later */
#ifndef ECOCCELL_V3_REGULATORY_H
#define ECOCCELL_V3_REGULATORY_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef enum {
    V3_LORA_US_DTS = 0,
    V3_LORA_FIXED_CHANNEL,
    V3_LORA_FHSS_EXPERIMENTAL,
    V3_LORA_RAW_FIXED_125K
} v3_lora_mode_t;

typedef struct {
    const char *profile_id;
    const char *market;
    const char *module_sku;
    const char *antenna_id;
    const char *firmware_image;
    v3_lora_mode_t mode;
    uint32_t bandwidth_hz;
    uint8_t spreading_factor;
    uint32_t min_hz;
    uint32_t max_hz;
    float max_power_dbm;
    float antenna_gain_dbi;
    bool sale_allowed;
} v3_radio_profile_t;

typedef struct {
    uint8_t atsf;
    uint8_t atbw;
    uint8_t atp2p_power;
    bool ok;
    char error[96];
} v3_rak_config_t;

bool v3_profile_validate(const v3_radio_profile_t *profile,
                         char *error, size_t error_len);
v3_rak_config_t v3_rak_config(const v3_radio_profile_t *profile);
const char *v3_lora_mode_name(v3_lora_mode_t mode);

#endif
