// SPDX-License-Identifier: AGPL-3.0-or-later
#include "rtc_rx8900.h"

uint8_t rtc_bcd_encode(uint8_t v)
{
    if (v > 99u) { return 0xFF; }
    return (uint8_t)(((v / 10u) << 4) | (v % 10u));
}

uint8_t rtc_bcd_decode(uint8_t bcd)
{
    uint8_t hi = (uint8_t)(bcd >> 4), lo = (uint8_t)(bcd & 0x0F);
    if (hi > 9u || lo > 9u) { return 0xFF; }
    return (uint8_t)(hi * 10u + lo);
}

static bool leap(uint16_t y)
{
    return (y % 4u == 0u && y % 100u != 0u) || y % 400u == 0u;
}

bool rtc_time_valid(const rtc_time_t *t)
{
    static const uint8_t dim[] = { 31,28,31,30,31,30,31,31,30,31,30,31 };
    if (!t || t->year < 2000u || t->year > 2199u ||
        t->month < 1u || t->month > 12u ||
        t->hour > 23u || t->minute > 59u || t->second > 59u) {
        return false;
    }
    uint8_t days = dim[t->month - 1u];
    if (t->month == 2u && leap(t->year)) { days = 29u; }
    return t->day >= 1u && t->day <= days;
}

bool rtc_regs_encode(const rtc_time_t *t, uint8_t regs[7])
{
    if (!t || !regs || !rtc_time_valid(t)) { return false; }
    regs[0] = rtc_bcd_encode(t->second);
    regs[1] = rtc_bcd_encode(t->minute);
    regs[2] = rtc_bcd_encode(t->hour);
    regs[3] = 0;
    regs[4] = rtc_bcd_encode(t->day);
    regs[5] = rtc_bcd_encode(t->month);
    regs[6] = rtc_bcd_encode((uint8_t)(t->year - 2000u));
    return true;
}

bool rtc_regs_decode(const uint8_t regs[7], rtc_time_t *t)
{
    if (!regs || !t) { return false; }
    uint8_t sec = rtc_bcd_decode(regs[0] & 0x7F);
    uint8_t min = rtc_bcd_decode(regs[1] & 0x7F);
    uint8_t hr = rtc_bcd_decode(regs[2] & 0x3F);
    uint8_t day = rtc_bcd_decode(regs[4] & 0x3F);
    uint8_t mon = rtc_bcd_decode(regs[5] & 0x1F);
    uint8_t yr = rtc_bcd_decode(regs[6]);
    if (sec > 59u || min > 59u || hr > 23u || mon > 12u || yr > 99u) {
        return false;
    }
    *t = (rtc_time_t){ .year = (uint16_t)(2000u + yr), .month = mon,
                       .day = day, .hour = hr, .minute = min, .second = sec };
    return rtc_time_valid(t);
}

uint32_t rtc_time_to_epoch(const rtc_time_t *t)
{
    if (!rtc_time_valid(t)) { return 0; }
    /* days since epoch via civil arithmetic (Hinnant algorithm) */
    uint16_t y = t->year;
    uint8_t m = t->month;
    y = (uint16_t)(y - (m <= 2u));
    uint32_t era = (y + 0u) / 400u;
    unsigned yoe = y - era * 400u;
    unsigned mp = (m + 9u) % 12u;
    unsigned doy = (153u * mp + 2u) / 5u + t->day - 1u;
    unsigned doe = yoe * 365u + yoe / 4u - yoe / 100u + doy;
    int64_t days = (int64_t)era * 146097u + doe - 719468u;
    if (days < 0) { return 0; }
    return (uint32_t)days * 86400u + (uint32_t)t->hour * 3600u +
           (uint32_t)t->minute * 60u + t->second;
}

bool rtc_epoch_to_time(uint32_t epoch_s, rtc_time_t *t)
{
    if (!t) { return false; }
    uint32_t days = epoch_s / 86400u;
    uint32_t rem = epoch_s % 86400u;
    int64_t z = (int64_t)days + 719468;
    int64_t era = z / 146097;
    unsigned doe = (unsigned)(z - era * 146097);
    unsigned yoe = (doe - doe / 1460u + doe / 36524u - doe / 146096u) / 365u;
    int64_t y = (int64_t)yoe + era * 400;
    unsigned doy = doe - (365u * yoe + yoe / 4u - yoe / 100u);
    unsigned mp = (5u * doy + 2u) / 153u;
    t->day = (uint8_t)(doy - (153u * mp + 2u) / 5u + 1u);
    t->month = (uint8_t)(mp < 10u ? mp + 3u : mp - 9u);
    t->year = (uint16_t)(y + (t->month <= 2u));
    t->hour = (uint8_t)(rem / 3600u);
    t->minute = (uint8_t)((rem % 3600u) / 60u);
    t->second = (uint8_t)(rem % 60u);
    return rtc_time_valid(t);
}

#if defined(STM32U575xx)
/* HAL glue: compile-verified, validated on first article. */
#include "stm32u5xx_hal.h"
extern I2C_HandleTypeDef *env_i2c_handle(void);
#define RX8900_ADDR (0x32u << 1)

bool rtc_rx8900_init(void) { return env_i2c_handle() != 0; }

bool rtc_rx8900_read(rtc_time_t *t)
{
    uint8_t regs[7] = {0};
    I2C_HandleTypeDef *hi2c = env_i2c_handle();
    if (!hi2c || HAL_I2C_Mem_Read(hi2c, RX8900_ADDR, 0x00, 1, regs, 7, 100) != HAL_OK) {
        return false;
    }
    return rtc_regs_decode(regs, t);
}

bool rtc_rx8900_write(const rtc_time_t *t)
{
    uint8_t regs[7];
    I2C_HandleTypeDef *hi2c = env_i2c_handle();
    if (!hi2c || !rtc_regs_encode(t, regs)) { return false; }
    return HAL_I2C_Mem_Write(hi2c, RX8900_ADDR, 0x00, 1, regs, 7, 100) == HAL_OK;
}
#else
bool rtc_rx8900_init(void) { return false; }
bool rtc_rx8900_read(rtc_time_t *t) { (void)t; return false; }
bool rtc_rx8900_write(const rtc_time_t *t) { (void)t; return false; }
#endif
