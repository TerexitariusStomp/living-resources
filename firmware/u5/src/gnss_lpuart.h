// SPDX-License-Identifier: AGPL-3.0-or-later
/* ATGM332D GNSS over LPUART1 (PG7/PG8 with USART TX/RX pin swap, AF8, 115200). */
#ifndef ECOCELL_U5_GNSS_LPUART_H
#define ECOCELL_U5_GNSS_LPUART_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    bool valid;
    int32_t lat_e7;
    int32_t lon_e7;
    uint8_t sats;
    uint16_t hdop_x10;
} gnss_fix_t;

bool gnss_lpuart_init(void);
int  gnss_read_nmea(char *buf, uint16_t max, uint32_t to_ms);
bool gnss_nmea_checksum_valid(const char *nmea);
bool gnss_parse_gga(const char *nmea, gnss_fix_t *fix);
/* Parse UTC date/time from an RMC sentence into epoch seconds.
 * Returns 0 when invalid/not-fix. Pure logic, host-testable. */
uint32_t gnss_parse_rmc_time(const char *nmea);

#endif
