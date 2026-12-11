// SPDX-License-Identifier: AGPL-3.0-or-later
#ifndef ECOCELL_V3_SPOOL_H
#define ECOCELL_V3_SPOOL_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define V3_SPOOL_FILE_HEADER_SIZE 16u
#define V3_SPOOL_RECORD_HEADER_SIZE 8u
#define V3_SPOOL_RECORD_TRAILER_SIZE 2u
#define V3_SPOOL_MAX_PAYLOAD 240u
#define V3_SPOOL_MAX_RECORD \
    (V3_SPOOL_RECORD_HEADER_SIZE + V3_SPOOL_MAX_PAYLOAD + \
     V3_SPOOL_RECORD_TRAILER_SIZE)

bool v3_spool_file_header_encode(uint8_t out[V3_SPOOL_FILE_HEADER_SIZE]);
bool v3_spool_file_header_valid(const uint8_t *data, size_t length);
bool v3_spool_record_encode(uint8_t kind, const uint8_t *payload,
                            size_t payload_length, uint8_t *out,
                            size_t capacity, size_t *written);
bool v3_spool_record_decode(const uint8_t *data, size_t length,
                            uint8_t *kind, const uint8_t **payload,
                            size_t *payload_length);

#endif
