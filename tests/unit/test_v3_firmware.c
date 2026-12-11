// SPDX-License-Identifier: AGPL-3.0-or-later
#include "v3_frame.h"
#include "v3_power.h"
#include "v3_regulatory.h"
#include "v3_spool.h"
#include "v3_telemetry.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

static void regulatory_tests(void)
{
    const v3_radio_profile_t good = {
        .profile_id = "us-dts-500k-sf8-rak3172tni-test-v1",
        .market = "US",
        .module_sku = "RAK3172-T-9-SM-NI",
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

    bad = good;
    bad.module_sku = "RAK3172-TE-9-SM-NI";
    assert(!v3_profile_validate(&bad, error, sizeof(error)));

    bad = good;
    bad.sale_allowed = false;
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
        .radio_profile = "us-dts-500k-sf8-rak3172tni-test-v1",
        .antenna_id = "rak-certified-2.3dbi-ipex-v1",
        .consent_scope = "field-audio-env-location",
    };
    assert(v3_frame_meta_valid(&meta));
    assert(v3_frame_crc16("123456789", 9) == 0x4B37);
    uint16_t link_crc = v3_link_crc16(0x11, 3, "abc");
    assert(link_crc != v3_link_crc16(0x12, 3, "abc"));
    assert(link_crc != v3_link_crc16(0x11, 4, "abc"));
    assert(link_crc != v3_link_crc16(0x11, 3, "abd"));
}

static void telemetry_tests(void)
{
    uint8_t wire[V3_TLM_ENV_SIZE];
    size_t written = 0;
    v3_env_record_t env = {
        .sequence = 0x01020304u,
        .uptime_ms = 0x10203040u,
        .valid = V3_ENV_TEMP_VALID | V3_ENV_RH_VALID |
                 V3_ENV_PRESSURE_VALID | V3_ENV_BARO_TEMP_VALID |
                 V3_ENV_LUX_VALID,
        .temp_c100 = -1234,
        .rh_x100 = 6543,
        .pressure_pa = 101325,
        .baro_temp_c100 = 2125,
        .lux_x10 = 987,
    };
    assert(v3_env_record_encode(&env, wire, sizeof(wire), &written));
    assert(written == V3_TLM_ENV_SIZE);
    assert(wire[0] == V3_TLM_VERSION && wire[1] == 0);
    assert(wire[2] == 0x04 && wire[3] == 0x03 &&
           wire[4] == 0x02 && wire[5] == 0x01);
    v3_env_record_t env_out = {0};
    assert(v3_env_record_decode(wire, written, &env_out));
    assert(env_out.sequence == env.sequence);
    assert(env_out.uptime_ms == env.uptime_ms);
    assert(env_out.valid == env.valid);
    assert(env_out.temp_c100 == env.temp_c100);
    assert(env_out.rh_x100 == env.rh_x100);
    assert(env_out.pressure_pa == env.pressure_pa);
    assert(env_out.baro_temp_c100 == env.baro_temp_c100);
    assert(env_out.lux_x10 == env.lux_x10);
    assert(!v3_env_record_decode(wire, written - 1, &env_out));
    wire[1] = 1;
    assert(!v3_env_record_decode(wire, written, &env_out));
    wire[1] = 0;
    wire[0] = 0xff;
    assert(!v3_env_record_decode(wire, written, &env_out));

    env.valid = 0;
    assert(!v3_env_record_encode(&env, wire, sizeof(wire), &written));
    env.valid = V3_ENV_TEMP_VALID;
    env.temp_c100 = 13000;
    assert(!v3_env_record_encode(&env, wire, sizeof(wire), &written));
    env.temp_c100 = 0;
    env.valid = 1u << 15;
    assert(!v3_env_record_encode(&env, wire, sizeof(wire), &written));

    uint8_t file_header[V3_SPOOL_FILE_HEADER_SIZE];
    assert(v3_spool_file_header_encode(file_header));
    assert(v3_spool_file_header_valid(file_header, sizeof(file_header)));
    file_header[9] = 1;
    assert(!v3_spool_file_header_valid(file_header, sizeof(file_header)));

    uint8_t power_wire[V3_TLM_POWER_SIZE];
    v3_power_record_t power = {
        .sequence = 42,
        .uptime_ms = 123456,
        .valid = V3_POWER_VBAT_VALID | V3_POWER_IBUS_VALID |
                 V3_POWER_CHARGE_VALID | V3_POWER_GOOD_VALID,
        .vbat_mv = 3912,
        .ibus_ma = -37,
        .charge_active = true,
        .power_good = true,
    };
    assert(v3_power_record_encode(&power, power_wire, sizeof(power_wire),
                                  &written));
    assert(written == V3_TLM_POWER_SIZE);
    v3_power_record_t power_out = {0};
    assert(v3_power_record_decode(power_wire, written, &power_out));
    assert(power_out.sequence == power.sequence);
    assert(power_out.uptime_ms == power.uptime_ms);
    assert(power_out.valid == power.valid);
    assert(power_out.vbat_mv == power.vbat_mv);
    assert(power_out.ibus_ma == power.ibus_ma);
    assert(power_out.charge_active && power_out.power_good);
    power.vbat_mv = 5100;
    assert(!v3_power_record_encode(&power, power_wire, sizeof(power_wire),
                                   &written));
    power.vbat_mv = 3912;
    power.valid = 1u << 14;
    assert(!v3_power_record_encode(&power, power_wire, sizeof(power_wire),
                                   &written));

    power.valid = V3_POWER_VBAT_VALID;
    power.ibus_ma = 0;
    power.charge_active = false;
    power.power_good = false;
    assert(v3_power_record_encode(&power, power_wire, sizeof(power_wire),
                                  &written));
    uint8_t spool[V3_SPOOL_MAX_RECORD];
    size_t spool_length = 0;
    assert(v3_spool_record_encode(V3_TLM_KIND_POWER, power_wire, written,
                                  spool, sizeof(spool), &spool_length));
    uint8_t kind = 0;
    const uint8_t *spooled_payload = NULL;
    size_t spooled_length = 0;
    assert(v3_spool_record_decode(spool, spool_length, &kind,
                                  &spooled_payload, &spooled_length));
    assert(kind == V3_TLM_KIND_POWER);
    assert(spooled_length == V3_TLM_POWER_SIZE);
    assert(memcmp(spooled_payload, power_wire, written) == 0);
    spool[spool_length - 1] ^= 1u;
    assert(!v3_spool_record_decode(spool, spool_length, &kind,
                                   &spooled_payload, &spooled_length));
}

int main(void)
{
    regulatory_tests();
    power_tests();
    frame_tests();
    telemetry_tests();
    puts("v3 firmware host tests passed");
    return 0;
}
