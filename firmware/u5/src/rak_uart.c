// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * RAK3172-TE (RUI3) AT bearer on USART1: PA9=USART1_TX / PA10=USART1_RX,
 * AF7, 115200 8N1. The US sale profile is a 500 kHz/SF8 DTS bearer; the
 * channel/power values are produced by tools/compliance/regulatory.py and
 * flashed per-unit at provisioning — firmware never invents a profile.
 */

#include "rak_uart.h"

#if defined(STM32U575xx)

#include <stdio.h>
#include <string.h>
#include "uartx.h"

#define RAK_BAUD 115200u
#define RAK_RESP_MAX 128u

static u5_uart_t rak;

bool rak_uart_init(void)
{
    return u5_uart_init(&rak, USART1, RAK_BAUD,
                        GPIOA, GPIO_PIN_9, GPIOA, GPIO_PIN_10,
                        GPIO_AF7_USART1);
}

int rak_at(const char *cmd, char *resp, uint16_t resp_max, uint32_t to_ms)
{
    if (!cmd) { return -1; }
    u5_uart_write(&rak, (const uint8_t *)cmd, (uint16_t)strlen(cmd), to_ms);
    u5_uart_write(&rak, (const uint8_t *)"\r\n", 2, to_ms);
    if (!resp) { return 0; }
    return u5_uart_read_line(&rak, resp, resp_max, to_ms);
}

bool rak_config_p2p_dts(uint32_t freq_hz, uint8_t sf, uint16_t bw_khz)
{
    char cmd[64];
    char resp[RAK_RESP_MAX];
    /* RUI3: AT+NWM=0 selects P2P; AT+P2P=freq:sf:bw:cr:preamble:power */
    if (rak_at("AT+NWM=0", resp, sizeof(resp), 1000) < 0) { return false; }
    int n = snprintf(cmd, sizeof(cmd), "AT+P2P=%lu:%u:%u:1:8:14",
                     (unsigned long)freq_hz, (unsigned)sf, (unsigned)bw_khz);
    return n > 0 && rak_at(cmd, resp, sizeof(resp), 1000) >= 0;
}

int rak_psend(const uint8_t *payload, uint16_t len)
{
    if (!payload || !len || len > 240u) { return -1; }
    char cmd[16 + 240 * 2];
    char resp[RAK_RESP_MAX];
    int n = snprintf(cmd, sizeof(cmd), "AT+PSEND=");
    for (uint16_t i = 0; i < len; i++) {
        n += snprintf(cmd + n, sizeof(cmd) - (size_t)n, "%02X", payload[i]);
    }
    return rak_at(cmd, resp, sizeof(resp), 2000) >= 0 ? (int)len : -1;
}

#else

bool rak_uart_init(void) { return false; }
int  rak_at(const char *c, char *r, uint16_t m, uint32_t t)
        { (void)c; (void)r; (void)m; (void)t; return -1; }
bool rak_config_p2p_dts(uint32_t f, uint8_t s, uint16_t b)
        { (void)f; (void)s; (void)b; return false; }
int  rak_psend(const uint8_t *p, uint16_t l) { (void)p; (void)l; return -1; }

#endif
