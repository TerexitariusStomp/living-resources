// SPDX-License-Identifier: AGPL-3.0-or-later
/* Record layout: [version u8][reserved u8=0][epoch block 16 bytes][fields]. */
#include "v3_telemetry2.h"

#include <string.h>

static void put16(uint8_t *o, uint16_t v) { o[0] = (uint8_t)v; o[1] = (uint8_t)(v >> 8); }
static void put32(uint8_t *o, uint32_t v) { put16(o, (uint16_t)v); put16(o + 2, (uint16_t)(v >> 16)); }
static uint16_t get16(const uint8_t *d) { return (uint16_t)d[0] | ((uint16_t)d[1] << 8); }
static uint32_t get32(const uint8_t *d) { return (uint32_t)get16(d) | ((uint32_t)get16(d + 2) << 16); }

bool v3_epoch_valid(const v3_epoch_t *t)
{
    if (!t) { return false; }
    if (t->clock_source > V3_CLOCK_GNSS_PPS) { return false; }
    if (t->epoch_ms > 999u) { return false; }
    if (t->clock_source == V3_CLOCK_UPTIME && t->epoch_s) { return false; }
    if (t->clock_source != V3_CLOCK_UPTIME && !t->epoch_s) { return false; }
    return true;
}

bool v3_epoch_encode(const v3_epoch_t *t, uint8_t *out)
{
    if (!t || !out || !v3_epoch_valid(t)) { return false; }
    memset(out, 0, 16);
    put32(out, t->sequence);
    put32(out + 4, t->uptime_ms);
    put32(out + 8, t->epoch_s);
    put16(out + 12, t->epoch_ms);
    out[14] = t->clock_source;
    return true;
}

bool v3_epoch_decode(const uint8_t *d, v3_epoch_t *t)
{
    if (!d || !t) { return false; }
    t->sequence = get32(d);
    t->uptime_ms = get32(d + 4);
    t->epoch_s = get32(d + 8);
    t->epoch_ms = get16(d + 12);
    t->clock_source = d[14];
    return v3_epoch_valid(t);
}

static bool head(uint8_t *out, size_t cap, size_t size)
{
    if (!out || cap < size) { return false; }
    memset(out, 0, size);
    out[0] = V3_TLM_VERSION2;
    return true;
}

static bool check_head(const uint8_t *d, size_t len, size_t size)
{
    return d && len == size && d[0] == V3_TLM_VERSION2 && d[1] == 0;
}

bool v3_gnss_encode(const v3_gnss_record_t *r, uint8_t *out, size_t cap, size_t *written)
{
    if (!r || !written || !head(out, cap, V3_TLM_GNSS_SIZE)) { return false; }
    if (r->sats > 64u || (r->fix_valid && !r->time.epoch_s)) { return false; }
    if (!v3_epoch_encode(&r->time, out + 2)) { return false; }
    put32(out + 18, (uint32_t)r->lat_e7);
    put32(out + 22, (uint32_t)r->lon_e7);
    out[26] = r->sats;
    put16(out + 27, r->hdop_x10);
    out[29] = r->fix_valid ? 1u : 0u;
    *written = V3_TLM_GNSS_SIZE;
    return true;
}

bool v3_gnss_decode(const uint8_t *d, size_t len, v3_gnss_record_t *r)
{
    if (!r || !check_head(d, len, V3_TLM_GNSS_SIZE)) { return false; }
    if (!v3_epoch_decode(d + 2, &r->time)) { return false; }
    r->sequence = r->time.sequence;
    r->lat_e7 = (int32_t)get32(d + 18);
    r->lon_e7 = (int32_t)get32(d + 22);
    r->sats = d[26];
    r->hdop_x10 = get16(d + 27);
    r->fix_valid = d[29] ? 1u : 0u;
    if (r->sats > 64u || (r->fix_valid && !r->time.epoch_s)) { return false; }
    return true;
}

bool v3_health_encode(const v3_health_record_t *r, uint8_t *out, size_t cap, size_t *written)
{
    if (!r || !written || !head(out, cap, V3_TLM_HEALTH_SIZE)) { return false; }
    if (!v3_epoch_encode(&r->time, out + 2)) { return false; }
    put16(out + 18, r->vbat_mv);
    put32(out + 20, r->sd_free_kb);
    put16(out + 24, r->fault_count);
    put16(out + 26, (uint16_t)r->temp_c100);
    out[28] = r->clock_source;
    put16(out + 29, r->uptime_days);
    *written = V3_TLM_HEALTH_SIZE;
    return true;
}

bool v3_health_decode(const uint8_t *d, size_t len, v3_health_record_t *r)
{
    if (!r || !check_head(d, len, V3_TLM_HEALTH_SIZE)) { return false; }
    if (!v3_epoch_decode(d + 2, &r->time)) { return false; }
    r->sequence = r->time.sequence;
    r->vbat_mv = get16(d + 18);
    r->sd_free_kb = get32(d + 20);
    r->fault_count = get16(d + 24);
    r->temp_c100 = (int16_t)get16(d + 26);
    r->clock_source = d[28];
    r->uptime_days = get16(d + 29);
    return r->clock_source <= V3_CLOCK_GNSS_PPS;
}

bool v3_trig_encode(const v3_trig_record_t *r, uint8_t *out, size_t cap, size_t *written)
{
    if (!r || !written || !head(out, cap, V3_TLM_TRIG_SIZE)) { return false; }
    if (r->source < V3_TRIG_AUDIO_ACTIVITY || r->source > V3_TRIG_MANUAL) { return false; }
    if (!v3_epoch_encode(&r->time, out + 2)) { return false; }
    out[18] = r->source;
    put16(out + 19, r->detail);
    *written = V3_TLM_TRIG_SIZE;
    return true;
}

bool v3_trig_decode(const uint8_t *d, size_t len, v3_trig_record_t *r)
{
    if (!r || !check_head(d, len, V3_TLM_TRIG_SIZE)) { return false; }
    if (!v3_epoch_decode(d + 2, &r->time)) { return false; }
    r->sequence = r->time.sequence;
    r->source = d[18];
    r->detail = get16(d + 19);
    return r->source >= V3_TRIG_AUDIO_ACTIVITY && r->source <= V3_TRIG_MANUAL;
}

bool v3_deploy_encode(const v3_deploy_record_t *r, uint8_t *out, size_t cap, size_t *written)
{
    if (!r || !written || !head(out, cap, V3_TLM_DEPLOY_SIZE)) { return false; }
    if (!v3_epoch_encode(&r->time, out + 2)) { return false; }
    out[18] = r->opening ? 1u : 0u;
    put32(out + 19, (uint32_t)r->lat_e7);
    put32(out + 23, (uint32_t)r->lon_e7);
    out[27] = r->consent_scope;
    memcpy(out + 28, r->node_id, 24);
    *written = V3_TLM_DEPLOY_SIZE;
    return true;
}

bool v3_deploy_decode(const uint8_t *d, size_t len, v3_deploy_record_t *r)
{
    if (!r || !check_head(d, len, V3_TLM_DEPLOY_SIZE)) { return false; }
    if (!v3_epoch_decode(d + 2, &r->time)) { return false; }
    r->sequence = r->time.sequence;
    r->opening = d[18] ? 1u : 0u;
    r->lat_e7 = (int32_t)get32(d + 19);
    r->lon_e7 = (int32_t)get32(d + 23);
    r->consent_scope = d[27];
    memcpy(r->node_id, d + 28, 24);
    return true;
}
