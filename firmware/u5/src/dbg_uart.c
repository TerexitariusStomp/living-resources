// SPDX-License-Identifier: AGPL-3.0-or-later
/* USART3 debug console (PD8/PD9, AF7, 115200). Bring-up only — the
 * shipping profile can leave this un-initialized. */

#include "dbg_uart.h"

#include <stdarg.h>
#include <stdio.h>
#include <string.h>

#if defined(STM32U575xx)
#include "uartx.h"
static u5_uart_t dbg;
#endif

bool dbg_uart_init(void)
{
#if defined(STM32U575xx)
    return u5_uart_init(&dbg, USART3, 115200,
                        GPIOD, GPIO_PIN_8, GPIOD, GPIO_PIN_9,
                        GPIO_AF7_USART3);
#else
    return false;
#endif
}

void dbg_puts(const char *s)
{
#if defined(STM32U575xx)
    u5_uart_write(&dbg, (const uint8_t *)s, (uint16_t)strlen(s), 50);
#else
    (void)s;
#endif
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
