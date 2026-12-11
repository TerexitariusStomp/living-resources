// SPDX-License-Identifier: AGPL-3.0-or-later
#ifndef ECOCELL_V3_TELEMETRY_H
#define ECOCELL_V3_TELEMETRY_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* Local U5<->S3 telemetry kinds; distinct from the uplink JSON frame tags. */
#define V3_TLM_KIND_ENV 0x11u
#define V3_TLM_KIND_POWER 0x12u
#define V3_TLM_VERSION 1u
#define V3_TLM_ENV_SIZE 24u
#define V3_TLM_POWER_SIZE 18u

enum {
    V3_ENV_TEMP_VALID = 1u << 0,
    V3_ENV_RH_VALID = 1u << 1,
    V3_ENV_PRESSURE_VALID = 1u << 2,
    V3_ENV_BARO_TEMP_VALID = 1u << 3,
    V3_ENV_LUX_VALID = 1u << 4,
    V3_ENV_VALID_MASK = (1u << 5) - 1u,
};

enum {
    V3_POWER_VBAT_VALID = 1u << 0,
    V3_POWER_IBUS_VALID = 1u << 1,
    V3_POWER_CHARGE_VALID = 1u << 2,
    V3_POWER_GOOD_VALID = 1u << 3,
    V3_POWER_VALID_MASK = (1u << 4) - 1u,
};

typedef struct {
    uint32_t sequence;
    uint32_t uptime_ms;
    uint16_t valid;
    int16_t temp_c100;
    uint16_t rh_x100;
    int32_t pressure_pa;
    int16_t baro_temp_c100;
    uint16_t lux_x10;
} v3_env_record_t;

typedef struct {
    uint32_t sequence;
    uint32_t uptime_ms;
    uint16_t valid;
    uint16_t vbat_mv;
    int16_t ibus_ma;
    bool charge_active;
    bool power_good;
} v3_power_record_t;

bool v3_env_record_encode(const v3_env_record_t *record, uint8_t *out,
                          size_t capacity, size_t *written);
bool v3_env_record_decode(const uint8_t *data, size_t length,
                          v3_env_record_t *record);
bool v3_power_record_encode(const v3_power_record_t *record, uint8_t *out,
                            size_t capacity, size_t *written);
bool v3_power_record_decode(const uint8_t *data, size_t length,
                            v3_power_record_t *record);

#endif
