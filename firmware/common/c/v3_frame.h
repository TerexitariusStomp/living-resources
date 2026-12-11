/* SPDX-License-Identifier: AGPL-3.0-or-later */
#ifndef ECOCCELL_V3_FRAME_H
#define ECOCCELL_V3_FRAME_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    const char *frame_type;
    const char *node_id;
    uint64_t timestamp_s;
    const char *hardware_rev;
    const char *firmware_rev;
    const char *radio_profile;
    const char *antenna_id;
    const char *consent_scope;
} v3_frame_meta_t;

bool v3_frame_meta_valid(const v3_frame_meta_t *meta);
uint16_t v3_frame_crc16(const void *data, uint32_t len);
uint16_t v3_link_crc16(uint8_t kind, uint16_t len, const void *payload);

#endif
