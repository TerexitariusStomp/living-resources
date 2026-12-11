// SPDX-License-Identifier: AGPL-3.0-or-later
/* U5 link on UART1: IO42 TX / IO41 RX, wire v2 CRC covers kind/length/data. */
#ifndef ECOCELL_S3_U5_LINK_H
#define ECOCELL_S3_U5_LINK_H

#include <stdbool.h>
#include <stdint.h>

#define U5_LINK_MAX_PAYLOAD 240u

bool u5_link_init(void);
/* Read one complete frame and its kind; returns length, 0 on timeout, -1 bad. */
int  u5_link_recv(uint8_t *kind, uint8_t *payload, uint32_t max,
                  uint32_t to_ms);
int  u5_link_send(uint8_t ftype, const uint8_t *payload, uint32_t len);

#endif
