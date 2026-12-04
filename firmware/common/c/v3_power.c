// SPDX-License-Identifier: AGPL-3.0-or-later
#include "v3_power.h"

enum {
    V3_INPUT_OK_MV = 4600,
    V3_BAT_EMPTY_MV = 3000,
    V3_BAT_FULL_MV = 4250,
    V3_BAT_LOW_SAVE_MV = 3200,
    V3_NTC_MIN_C10 = 0,
    V3_NTC_MAX_C10 = 450
};

bool v3_battery_safe(const v3_power_input_t *in)
{
    return in && !in->protection_cutoff && in->battery_present &&
           in->battery_mv >= V3_BAT_EMPTY_MV &&
           in->battery_mv <= V3_BAT_FULL_MV;
}

bool v3_charge_allowed(const v3_power_input_t *in)
{
    return v3_battery_safe(in) && !in->charge_terminated &&
           in->battery_temp_c10 >= V3_NTC_MIN_C10 &&
           in->battery_temp_c10 <= V3_NTC_MAX_C10 &&
           in->input_mv >= V3_INPUT_OK_MV;
}

v3_power_mode_t v3_power_select(const v3_power_input_t *in)
{
    if (!in || in->protection_cutoff) return V3_PWR_FAULT;
    const bool input_ok = in->input_mv >= V3_INPUT_OK_MV;
    const bool battery_ok = v3_battery_safe(in);
    if (input_ok && v3_charge_allowed(in)) return V3_PWR_INPUT_AND_CHARGE;
    if (input_ok) return V3_PWR_INPUT_ONLY;
    if (battery_ok && in->battery_mv <= V3_BAT_LOW_SAVE_MV) return V3_PWR_LOW_BATTERY_SAVE;
    if (battery_ok) return V3_PWR_BATTERY_ONLY;
    return V3_PWR_FAULT;
}

const char *v3_power_mode_name(v3_power_mode_t mode)
{
    switch (mode) {
        case V3_PWR_FAULT: return "fault";
        case V3_PWR_BATTERY_ONLY: return "battery-only";
        case V3_PWR_INPUT_ONLY: return "input-only";
        case V3_PWR_INPUT_AND_CHARGE: return "input-and-charge";
        case V3_PWR_LOW_BATTERY_SAVE: return "low-battery-save";
        default: return "unknown";
    }
}
