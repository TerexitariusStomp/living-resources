// SPDX-License-Identifier: AGPL-3.0-or-later
/* Debug console on USART3 (PD8 TX / PD9 RX, AF7, 115200). */
#ifndef ECOCELL_U5_DBG_UART_H
#define ECOCELL_U5_DBG_UART_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

bool dbg_uart_init(void);
void dbg_puts(const char *s);
void dbg_printf(const char *fmt, ...);
int dbg_uart_write(const uint8_t *data, size_t length);

#endif
