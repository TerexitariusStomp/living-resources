// SPDX-License-Identifier: AGPL-3.0-or-later
#include "v3_telemetry.h"

#include <string.h>

static void put16(uint8_t *out, uint16_t value)
{
    out[0] = (uint8_t)value;
    out[1] = (uint8_t)(value >> 8);
}

static void put32(uint8_t *out, uint32_t value)
{
    put16(out, (uint16_t)value);
    put16(out + 2, (uint16_t)(value >> 16));
}

static uint16_t get16(const uint8_t *data)
{
    return (uint16_t)data[0] | ((uint16_t)data[1] << 8);
}

static uint32_t get32(const uint8_t *data)
{
    return (uint32_t)get16(data) | ((uint32_t)get16(data + 2) << 16);
}

static bool env_valid(const v3_env_record_t *r)
{
    if (!r || !r->valid || (r->valid & ~V3_ENV_VALID_MASK)) { return false; }
    if ((r->valid & V3_ENV_TEMP_VALID) &&
        (r->temp_c100 < -4000 || r->temp_c100 > 12500)) { return false; }
    if (!(r->valid & V3_ENV_TEMP_VALID) && r->temp_c100) { return false; }
    if ((r->valid & V3_ENV_RH_VALID) && r->rh_x100 > 10000u) { return false; }
    if (!(r->valid & V3_ENV_RH_VALID) && r->rh_x100) { return false; }
    if ((r->valid & V3_ENV_PRESSURE_VALID) &&
        (r->pressure_pa < 20000 || r->pressure_pa > 120000)) { return false; }
    if (!(r->valid & V3_ENV_PRESSURE_VALID) && r->pressure_pa) { return false; }
    if ((r->valid & V3_ENV_BARO_TEMP_VALID) &&
        (r->baro_temp_c100 < -4000 || r->baro_temp_c100 > 8500)) {
        return false;
    }
    if (!(r->valid & V3_ENV_BARO_TEMP_VALID) && r->baro_temp_c100) {
        return false;
    }
    if (!(r->valid & V3_ENV_LUX_VALID) && r->lux_x10) { return false; }
    return true;
}

static bool power_valid(const v3_power_record_t *r)
{
    if (!r || !r->valid || (r->valid & ~V3_POWER_VALID_MASK)) { return false; }
    if ((r->valid & V3_POWER_VBAT_VALID) && r->vbat_mv > 5000u) {
        return false;
    }
    if (!(r->valid & V3_POWER_VBAT_VALID) && r->vbat_mv) { return false; }
    if ((r->valid & V3_POWER_IBUS_VALID) &&
        (r->ibus_ma < -30000 || r->ibus_ma > 30000)) { return false; }
    if (!(r->valid & V3_POWER_IBUS_VALID) && r->ibus_ma) { return false; }
    if (!(r->valid & V3_POWER_CHARGE_VALID) && r->charge_active) {
        return false;
    }
    if (!(r->valid & V3_POWER_GOOD_VALID) && r->power_good) { return false; }
    return true;
}

bool v3_env_record_encode(const v3_env_record_t *r, uint8_t *out,
                          size_t capacity, size_t *written)
{
    if (!out || !written || capacity < V3_TLM_ENV_SIZE || !env_valid(r)) {
        return false;
    }
    memset(out, 0, V3_TLM_ENV_SIZE);
    out[0] = V3_TLM_VERSION;
    put32(out + 2, r->sequence);
    put32(out + 6, r->uptime_ms);
    put16(out + 10, r->valid);
    put16(out + 12, (uint16_t)r->temp_c100);
    put16(out + 14, r->rh_x100);
    put32(out + 16, (uint32_t)r->pressure_pa);
    put16(out + 20, (uint16_t)r->baro_temp_c100);
    put16(out + 22, r->lux_x10);
    *written = V3_TLM_ENV_SIZE;
    return true;
}

bool v3_env_record_decode(const uint8_t *data, size_t length,
                          v3_env_record_t *r)
{
    if (!data || !r || length != V3_TLM_ENV_SIZE ||
        data[0] != V3_TLM_VERSION || data[1] != 0) { return false; }
    r->sequence = get32(data + 2);
    r->uptime_ms = get32(data + 6);
    r->valid = get16(data + 10);
    r->temp_c100 = (int16_t)get16(data + 12);
    r->rh_x100 = get16(data + 14);
    r->pressure_pa = (int32_t)get32(data + 16);
    r->baro_temp_c100 = (int16_t)get16(data + 20);
    r->lux_x10 = get16(data + 22);
    return env_valid(r);
}

bool v3_power_record_encode(const v3_power_record_t *r, uint8_t *out,
                            size_t capacity, size_t *written)
{
    if (!out || !written || capacity < V3_TLM_POWER_SIZE || !power_valid(r)) {
        return false;
    }
    memset(out, 0, V3_TLM_POWER_SIZE);
    out[0] = V3_TLM_VERSION;
    put32(out + 2, r->sequence);
    put32(out + 6, r->uptime_ms);
    put16(out + 10, r->valid);
    put16(out + 12, r->vbat_mv);
    put16(out + 14, (uint16_t)r->ibus_ma);
    out[16] = r->charge_active ? 1u : 0u;
    out[17] = r->power_good ? 1u : 0u;
    *written = V3_TLM_POWER_SIZE;
    return true;
}

bool v3_power_record_decode(const uint8_t *data, size_t length,
                            v3_power_record_t *r)
{
    if (!data || !r || length != V3_TLM_POWER_SIZE ||
        data[0] != V3_TLM_VERSION || data[1] != 0 ||
        data[16] > 1u || data[17] > 1u) { return false; }
    r->sequence = get32(data + 2);
    r->uptime_ms = get32(data + 6);
    r->valid = get16(data + 10);
    r->vbat_mv = get16(data + 12);
    r->ibus_ma = (int16_t)get16(data + 14);
    r->charge_active = data[16] != 0;
    r->power_good = data[17] != 0;
    return power_valid(r);
}
