// SPDX-License-Identifier: AGPL-3.0-or-later
/* Shared polled-UART bring-up helper: pin mux + blocking TX + line RX. */

#include "uartx.h"

#if defined(STM32U575xx)

static void uart_clk_enable(USART_TypeDef *inst)
{
    if (inst == USART1) { __HAL_RCC_USART1_CLK_ENABLE(); }
    else if (inst == USART2) { __HAL_RCC_USART2_CLK_ENABLE(); }
    else if (inst == USART3) { __HAL_RCC_USART3_CLK_ENABLE(); }
    else if (inst == LPUART1) { __HAL_RCC_LPUART1_CLK_ENABLE(); }
}

static void gpio_clk_enable(GPIO_TypeDef *port)
{
    if (port == GPIOA) { __HAL_RCC_GPIOA_CLK_ENABLE(); }
    else if (port == GPIOB) { __HAL_RCC_GPIOB_CLK_ENABLE(); }
    else if (port == GPIOC) { __HAL_RCC_GPIOC_CLK_ENABLE(); }
    else if (port == GPIOD) { __HAL_RCC_GPIOD_CLK_ENABLE(); }
    else if (port == GPIOE) { __HAL_RCC_GPIOE_CLK_ENABLE(); }
    else if (port == GPIOG) { __HAL_RCC_GPIOG_CLK_ENABLE(); }
}

static bool uart_init_common(u5_uart_t *u, USART_TypeDef *inst, uint32_t baud,
                             GPIO_TypeDef *tx_port, uint16_t tx_pin,
                             GPIO_TypeDef *rx_port, uint16_t rx_pin,
                             uint32_t af, bool swap)
{
    GPIO_InitTypeDef g = {0};
    g.Mode = GPIO_MODE_AF_PP;
    g.Pull = GPIO_PULLUP;
    g.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
    g.Alternate = af;

    gpio_clk_enable(tx_port);
    gpio_clk_enable(rx_port);
    g.Pin = tx_pin;
    HAL_GPIO_Init(tx_port, &g);
    g.Pin = rx_pin;
    HAL_GPIO_Init(rx_port, &g);

    uart_clk_enable(inst);
    u->handle.Instance = inst;
    u->handle.Init.BaudRate = baud;
    u->handle.Init.WordLength = UART_WORDLENGTH_8B;
    u->handle.Init.StopBits = UART_STOPBITS_1;
    u->handle.Init.Parity = UART_PARITY_NONE;
    u->handle.Init.Mode = UART_MODE_TX_RX;
    u->handle.Init.HwFlowCtl = UART_HWCONTROL_NONE;
    u->handle.Init.OverSampling = UART_OVERSAMPLING_16;
    u->handle.Init.OneBitSampling = UART_ONE_BIT_SAMPLE_DISABLE;
    u->handle.Init.ClockPrescaler = UART_PRESCALER_DIV1;
    if (swap) {
        u->handle.AdvancedInit.AdvFeatureInit = UART_ADVFEATURE_SWAP_INIT;
        u->handle.AdvancedInit.Swap = UART_ADVFEATURE_SWAP_ENABLE;
    }
    return HAL_UART_Init(&u->handle) == HAL_OK;
}

bool u5_uart_init(u5_uart_t *u, USART_TypeDef *inst, uint32_t baud,
                  GPIO_TypeDef *tx_port, uint16_t tx_pin,
                  GPIO_TypeDef *rx_port, uint16_t rx_pin, uint32_t af)
{
    return uart_init_common(u, inst, baud, tx_port, tx_pin,
                            rx_port, rx_pin, af, false);
}

bool u5_uart_init_swapped(u5_uart_t *u, USART_TypeDef *inst, uint32_t baud,
                          GPIO_TypeDef *tx_port, uint16_t tx_pin,
                          GPIO_TypeDef *rx_port, uint16_t rx_pin, uint32_t af)
{
    return uart_init_common(u, inst, baud, tx_port, tx_pin,
                            rx_port, rx_pin, af, true);
}

int u5_uart_write(u5_uart_t *u, const uint8_t *buf, uint16_t len, uint32_t to_ms)
{
    return HAL_UART_Transmit(&u->handle, (uint8_t *)buf, len, to_ms) == HAL_OK
               ? (int)len : -1;
}

int u5_uart_read_line(u5_uart_t *u, char *buf, uint16_t max, uint32_t to_ms)
{
    uint16_t n = 0;
    while (n + 1 < max) {
        uint8_t c;
        if (HAL_UART_Receive(&u->handle, &c, 1, to_ms) != HAL_OK) {
            break;
        }
        if (c == '\n') { break; }
        if (c != '\r') { buf[n++] = (char)c; }
    }
    buf[n] = '\0';
    return (int)n;
}

#endif
