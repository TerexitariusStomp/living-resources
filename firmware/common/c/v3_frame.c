// SPDX-License-Identifier: AGPL-3.0-or-later
#include "v3_frame.h"

static bool nonempty(const char *s) { return s && s[0]; }

bool v3_frame_meta_valid(const v3_frame_meta_t *m)
{
    return m && nonempty(m->frame_type) && nonempty(m->node_id) &&
           m->timestamp_s && nonempty(m->hardware_rev) &&
           nonempty(m->firmware_rev) && nonempty(m->radio_profile) &&
           nonempty(m->antenna_id) && nonempty(m->consent_scope);
}

uint16_t v3_frame_crc16(const void *data, uint32_t len)
{
    const unsigned char *p = (const unsigned char *)data;
    uint16_t crc = 0xFFFFu;
    for (uint32_t i = 0; i < len; ++i) {
        crc ^= p[i];
        for (uint8_t bit = 0; bit < 8; ++bit) {
            crc = (crc & 1u) ? (uint16_t)((crc >> 1) ^ 0xA001u)
                             : (uint16_t)(crc >> 1);
        }
    }
    return crc;
}
