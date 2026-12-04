// SPDX-License-Identifier: AGPL-3.0-or-later
#include "v3_regulatory.h"

#include <stdio.h>
#include <string.h>

static void fail(char *error, size_t len, const char *message)
{
    if (error && len) {
        snprintf(error, len, "%s", message);
    }
}

static bool sku_allowed(const char *sku)
{
    return sku && (!strcmp(sku, "RAK3172-TE-9-SM-I") ||
                   !strcmp(sku, "RAK3172-TE-9-SM-NI"));
}

bool v3_profile_validate(const v3_radio_profile_t *p,
                         char *error, size_t error_len)
{
    if (!p) { fail(error, error_len, "missing radio profile"); return false; }
    if (!p->sale_allowed) { fail(error, error_len, "profile is not sale-enabled"); return false; }
    if (!sku_allowed(p->module_sku)) { fail(error, error_len, "unsupported RAK3172 SKU"); return false; }
    if (!p->antenna_id || !p->antenna_id[0]) { fail(error, error_len, "missing antenna identity"); return false; }
    if (p->antenna_gain_dbi > 6.0f) { fail(error, error_len, "antenna gain exceeds limit"); return false; }
    if (!p->firmware_image || strcmp(p->firmware_image, "RAK3172-T_latest")) {
        fail(error, error_len, "wrong RAK3172-T/TE firmware image"); return false;
    }
    if (p->max_hz <= p->min_hz) { fail(error, error_len, "invalid radio band"); return false; }
    if (p->mode == V3_LORA_US_DTS) {
        if (p->bandwidth_hz != 500000u || p->spreading_factor != 8u) {
            fail(error, error_len, "US DTS requires 500 kHz/SF8"); return false;
        }
    } else if (p->mode == V3_LORA_RAW_FIXED_125K) {
        fail(error, error_len, "raw fixed 125 kHz P2P is blocked"); return false;
    } else {
        fail(error, error_len, "mode is not sale-approved"); return false;
    }
    if (error && error_len) error[0] = '\0';
    return true;
}

v3_rak_config_t v3_rak_config(const v3_radio_profile_t *p)
{
    v3_rak_config_t cfg = {0};
    if (!v3_profile_validate(p, cfg.error, sizeof(cfg.error))) return cfg;
    cfg.atsf = p->spreading_factor;
    cfg.atbw = (uint8_t)(p->bandwidth_hz / 125000u);
    cfg.atp2p_power = (uint8_t)(p->max_power_dbm + 0.5f);
    cfg.ok = true;
    return cfg;
}

const char *v3_lora_mode_name(v3_lora_mode_t mode)
{
    switch (mode) {
        case V3_LORA_US_DTS: return "us-dts-500k-sf8";
        case V3_LORA_FIXED_CHANNEL: return "fixed-channel";
        case V3_LORA_FHSS_EXPERIMENTAL: return "fhss-experimental";
        case V3_LORA_RAW_FIXED_125K: return "raw-fixed-125k";
        default: return "unknown";
    }
}
