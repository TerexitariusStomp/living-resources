// SPDX-License-Identifier: AGPL-3.0-or-later
/* Shared UART bring-up helper for the EcoCell v3 U5 firmware. */
#ifndef ECOCELL_U5_UARTX_H
#define ECOCELL_U5_UARTX_H

#include <stdbool.h>
#include <stdint.h>

#if defined(STM32U575xx)
#include "stm32u5xx_hal.h"

typedef struct {
    UART_HandleTypeDef handle;
} u5_uart_t;

bool u5_uart_init(u5_uart_t *u, USART_TypeDef *inst, uint32_t baud,
                  GPIO_TypeDef *tx_port, uint16_t tx_pin,
                  GPIO_TypeDef *rx_port, uint16_t rx_pin, uint32_t af);
/* Same as u5_uart_init, with the USART TX/RX pin-swap feature enabled. */
bool u5_uart_init_swapped(u5_uart_t *u, USART_TypeDef *inst, uint32_t baud,
                          GPIO_TypeDef *tx_port, uint16_t tx_pin,
                          GPIO_TypeDef *rx_port, uint16_t rx_pin, uint32_t af);
int  u5_uart_write(u5_uart_t *u, const uint8_t *buf, uint16_t len, uint32_t to_ms);
int  u5_uart_read_line(u5_uart_t *u, char *buf, uint16_t max, uint32_t to_ms);
#endif

#endif
