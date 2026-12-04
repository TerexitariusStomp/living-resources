// SPDX-License-Identifier: AGPL-3.0-or-later
#include "v3_frame.h"
#include "v3_power.h"
#include "v3_regulatory.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

static void regulatory_tests(void)
{
    const v3_radio_profile_t good = {
        .profile_id = "us-dts-500k-sf8-rak3172te-v1",
        .market = "US",
        .module_sku = "RAK3172-TE-9-SM-I",
        .antenna_id = "rak-certified-2.3dbi-ipex-v1",
        .firmware_image = "RAK3172-T_latest",
        .mode = V3_LORA_US_DTS,
        .bandwidth_hz = 500000,
        .spreading_factor = 8,
        .min_hz = 903000000,
        .max_hz = 914200000,
        .max_power_dbm = 21.0f,
        .antenna_gain_dbi = 2.3f,
        .sale_allowed = true,
    };
    char error[96] = {0};
    assert(v3_profile_validate(&good, error, sizeof(error)));
    v3_rak_config_t cfg = v3_rak_config(&good);
    assert(cfg.ok && cfg.atsf == 8 && cfg.atbw == 4 && cfg.atp2p_power == 21);

    v3_radio_profile_t bad = good;
    bad.mode = V3_LORA_RAW_FIXED_125K;
    bad.bandwidth_hz = 125000;
    bad.spreading_factor = 12;
    assert(!v3_profile_validate(&bad, error, sizeof(error)));
    assert(strstr(error, "blocked"));

    bad = good;
    bad.module_sku = "Ra-01SH";
    assert(!v3_profile_validate(&bad, error, sizeof(error)));
}

static void power_tests(void)
{
    v3_power_input_t in = {
        .input_mv = 5000,
        .battery_mv = 3900,
        .battery_temp_c10 = 250,
        .battery_present = true,
        .protection_cutoff = false,
        .charge_terminated = false,
    };
    assert(v3_power_select(&in) == V3_PWR_INPUT_AND_CHARGE);
    in.input_mv = 0;
    assert(v3_power_select(&in) == V3_PWR_BATTERY_ONLY);
    in.battery_mv = 3150;
    assert(v3_power_select(&in) == V3_PWR_LOW_BATTERY_SAVE);
    in.protection_cutoff = true;
    assert(v3_power_select(&in) == V3_PWR_FAULT);
    in.protection_cutoff = false;
    in.input_mv = 5200;
    in.battery_mv = 3900;
    in.battery_temp_c10 = 500;
    assert(v3_power_select(&in) == V3_PWR_INPUT_ONLY);
}

static void frame_tests(void)
{
    const v3_frame_meta_t meta = {
        .frame_type = "PWR1",
        .node_id = "ecv3-000001",
        .timestamp_s = 1,
        .hardware_rev = "v3.0-pilot",
        .firmware_rev = "u5-0+s3-0",
        .radio_profile = "us-dts-500k-sf8-rak3172te-v1",
        .antenna_id = "rak-certified-2.3dbi-ipex-v1",
        .consent_scope = "field-audio-env-location",
    };
    assert(v3_frame_meta_valid(&meta));
    assert(v3_frame_crc16("123456789", 9) == 0x4B37);
}

int main(void)
{
    regulatory_tests();
    power_tests();
    frame_tests();
    puts("v3 firmware host tests passed");
    return 0;
}
