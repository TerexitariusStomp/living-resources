// SPDX-License-Identifier: AGPL-3.0-or-later
/* USART3 debug console (PD8/PD9, AF7, 115200). Bring-up only — the
 * shipping profile can leave this un-initialized. */

#include "dbg_uart.h"

#include <stdarg.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>

#if defined(STM32U575xx)
#include "uartx.h"
static u5_uart_t dbg;
static bool dbg_ready;
#endif

bool dbg_uart_init(void)
{
#if defined(STM32U575xx)
    dbg_ready = u5_uart_init(&dbg, USART3, 115200,
                             GPIOD, GPIO_PIN_8, GPIOD, GPIO_PIN_9,
                             GPIO_AF7_USART3);
    return dbg_ready;
#else
    return false;
#endif
}

int dbg_uart_write(const uint8_t *data, size_t length)
{
#if defined(STM32U575xx)
    if (!dbg_ready || (!data && length) || length > INT_MAX) {
        return -1;
    }
    size_t sent = 0;
    while (sent < length) {
        size_t remaining = length - sent;
        uint16_t chunk = remaining > UINT16_MAX ? UINT16_MAX : (uint16_t)remaining;
        int result = u5_uart_write(&dbg, data + sent, chunk, 50);
        if (result < 0) {
            return sent ? (int)sent : -1;
        }
        sent += (size_t)result;
    }
    return (int)sent;
#else
    (void)data;
    (void)length;
    return -1;
#endif
}

void dbg_puts(const char *s)
{
    if (s) {
        (void)dbg_uart_write((const uint8_t *)s, strlen(s));
    }
}

void dbg_printf(const char *fmt, ...)
{
    char buf[160];
    va_list ap;
    va_start(ap, fmt);
    int n = vsnprintf(buf, sizeof(buf), fmt, ap);
    va_end(ap);
    if (n > 0) { dbg_puts(buf); }
}
