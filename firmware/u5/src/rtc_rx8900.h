// SPDX-License-Identifier: AGPL-3.0-or-later
/* RX8900CE RTC: BCD conversion + validation are pure logic (host-tested);
 * I2C transactions are compile-verified HAL glue. I2C addr 0x32 (7-bit). */
#ifndef ECOCELL_U5_RTC_RX8900_H
#define ECOCELL_U5_RTC_RX8900_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint16_t year;   /* full year e.g. 2026 */
    uint8_t month;   /* 1..12 */
    uint8_t day;     /* 1..31 */
    uint8_t hour;    /* 0..23 */
    uint8_t minute;  /* 0..59 */
    uint8_t second;  /* 0..59 */
} rtc_time_t;

uint8_t rtc_bcd_encode(uint8_t binary);
uint8_t rtc_bcd_decode(uint8_t bcd);
bool rtc_time_valid(const rtc_time_t *t);
/* encode/decode the 7-byte register block SEC MIN HOUR WEEKDAY DAY MONTH YEAR */
bool rtc_regs_encode(const rtc_time_t *t, uint8_t regs[7]);
bool rtc_regs_decode(const uint8_t regs[7], rtc_time_t *t);
/* epoch conversion shared with guano/telemetry time discipline */
uint32_t rtc_time_to_epoch(const rtc_time_t *t);
bool rtc_epoch_to_time(uint32_t epoch_s, rtc_time_t *t);

bool rtc_rx8900_init(void);
bool rtc_rx8900_read(rtc_time_t *t);
bool rtc_rx8900_write(const rtc_time_t *t);

#endif
