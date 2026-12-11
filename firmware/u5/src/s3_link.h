// SPDX-License-Identifier: AGPL-3.0-or-later
/* U5<->S3 framed link on USART2 (PA2 TX / PA3 RX, AF7, 115200). */
#ifndef ECOCELL_U5_S3_LINK_H
#define ECOCELL_U5_S3_LINK_H

#include <stdbool.h>
#include <stdint.h>

bool s3_link_init(void);
int  s3_link_send(uint8_t kind, const uint8_t *payload, uint16_t len);
int  s3_link_read_frame(uint8_t *kind, uint8_t *buf, uint16_t max, uint32_t to_ms);

#endif
