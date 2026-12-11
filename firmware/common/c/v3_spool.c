// SPDX-License-Identifier: AGPL-3.0-or-later
#include "v3_spool.h"

#include <string.h>

#include "v3_frame.h"
#include "v3_telemetry.h"

static const uint8_t file_magic[8] = {'E', 'C', 'O', 'C', 'E', 'L', 'L', 'G'};
static const uint8_t record_magic[4] = {'E', 'C', 'V', '3'};

static void put16(uint8_t *out, uint16_t value)
{
    out[0] = (uint8_t)value;
    out[1] = (uint8_t)(value >> 8);
}

static uint16_t get16(const uint8_t *data)
{
    return (uint16_t)data[0] | ((uint16_t)data[1] << 8);
}

static bool telemetry_valid(uint8_t kind, const uint8_t *payload, size_t len)
{
    if (kind == V3_TLM_KIND_ENV) {
        v3_env_record_t record;
        return v3_env_record_decode(payload, len, &record);
    }
    if (kind == V3_TLM_KIND_POWER) {
        v3_power_record_t record;
        return v3_power_record_decode(payload, len, &record);
    }
    return false;
}

bool v3_spool_file_header_encode(uint8_t out[V3_SPOOL_FILE_HEADER_SIZE])
{
    if (!out) { return false; }
    memset(out, 0, V3_SPOOL_FILE_HEADER_SIZE);
    memcpy(out, file_magic, sizeof(file_magic));
    out[8] = 1u;
    put16(out + 14, v3_frame_crc16(out, 14));
    return true;
}

bool v3_spool_file_header_valid(const uint8_t *data, size_t length)
{
    if (!data || length != V3_SPOOL_FILE_HEADER_SIZE ||
        memcmp(data, file_magic, sizeof(file_magic)) != 0 ||
        data[8] != 1u || data[9] || data[10] || data[11] ||
        data[12] || data[13]) {
        return false;
    }
    return get16(data + 14) == v3_frame_crc16(data, 14);
}

bool v3_spool_record_encode(uint8_t kind, const uint8_t *payload,
                            size_t payload_length, uint8_t *out,
                            size_t capacity, size_t *written)
{
    if (!payload || !out || !written || payload_length > V3_SPOOL_MAX_PAYLOAD ||
        capacity < V3_SPOOL_RECORD_HEADER_SIZE + payload_length +
                   V3_SPOOL_RECORD_TRAILER_SIZE ||
        !telemetry_valid(kind, payload, payload_length)) {
        return false;
    }
    memcpy(out, record_magic, sizeof(record_magic));
    out[4] = 1u;
    out[5] = kind;
    put16(out + 6, (uint16_t)payload_length);
    memcpy(out + V3_SPOOL_RECORD_HEADER_SIZE, payload, payload_length);
    size_t crc_offset = V3_SPOOL_RECORD_HEADER_SIZE + payload_length;
    put16(out + crc_offset, v3_frame_crc16(out, (uint32_t)crc_offset));
    *written = crc_offset + V3_SPOOL_RECORD_TRAILER_SIZE;
    return true;
}

bool v3_spool_record_decode(const uint8_t *data, size_t length,
                            uint8_t *kind, const uint8_t **payload,
                            size_t *payload_length)
{
    if (!data || !kind || !payload || !payload_length ||
        length < V3_SPOOL_RECORD_HEADER_SIZE + V3_SPOOL_RECORD_TRAILER_SIZE ||
        memcmp(data, record_magic, sizeof(record_magic)) != 0 ||
        data[4] != 1u) {
        return false;
    }
    size_t plen = get16(data + 6);
    size_t crc_offset = V3_SPOOL_RECORD_HEADER_SIZE + plen;
    if (plen > V3_SPOOL_MAX_PAYLOAD ||
        length != crc_offset + V3_SPOOL_RECORD_TRAILER_SIZE ||
        get16(data + crc_offset) != v3_frame_crc16(data, (uint32_t)crc_offset) ||
        !telemetry_valid(data[5], data + V3_SPOOL_RECORD_HEADER_SIZE, plen)) {
        return false;
    }
    *kind = data[5];
    *payload = data + V3_SPOOL_RECORD_HEADER_SIZE;
    *payload_length = plen;
    return true;
}
