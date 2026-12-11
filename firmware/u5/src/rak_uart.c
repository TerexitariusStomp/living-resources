// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * RAK3172-T (RUI3) AT control port on USART1: PA9/PA10, AF7,
 * 115200 8N1. The v3.2 copper connects those pins straight to RAK UART2
 * TX/RX, so this port deliberately enables the STM32 USART TX/RX pin-swap
 * feature: PA9 becomes RX and PA10 becomes TX. The US sale profile is a
 * 500 kHz/SF8 DTS bearer; the
 * channel/power values are produced by tools/compliance/regulatory.py and
 * flashed per-unit at provisioning — firmware never invents a profile.
 */

#include "rak_uart.h"

static const uint32_t us_dts_channels_hz[] = {
    903000000u, 904600000u, 906200000u, 907800000u,
    909400000u, 911000000u, 912600000u, 914200000u,
};

bool rak_dts_params_valid(uint32_t freq_hz, uint8_t sf, uint16_t bw_khz,
                          uint8_t power_dbm)
{
    bool channel = false;
    for (unsigned i = 0; i < sizeof(us_dts_channels_hz) / sizeof(us_dts_channels_hz[0]); ++i) {
        channel |= freq_hz == us_dts_channels_hz[i];
    }
    return channel && sf == 8u && bw_khz == 500u &&
           power_dbm >= 5u && power_dbm <= 21u;
}

#if defined(STM32U575xx)

#include <stdio.h>
#include <string.h>
#include "uartx.h"

#define RAK_BAUD 115200u
#define RAK_RESP_MAX 128u

static u5_uart_t rak;

bool rak_uart_init(void)
{
    return u5_uart_init_swapped(&rak, USART1, RAK_BAUD,
                                GPIOA, GPIO_PIN_9, GPIOA, GPIO_PIN_10,
                                GPIO_AF7_USART1);
}

int rak_at(const char *cmd, char *resp, uint16_t resp_max, uint32_t to_ms)
{
    if (!cmd) { return -1; }
    size_t cmd_len = strlen(cmd);
    if (cmd_len > UINT16_MAX ||
        u5_uart_write(&rak, (const uint8_t *)cmd, (uint16_t)cmd_len,
                      to_ms) != (int)cmd_len ||
        u5_uart_write(&rak, (const uint8_t *)"\r\n", 2, to_ms) != 2) {
        return -1;
    }
    if (!resp) { return 0; }
    if (resp_max < 2) { return -1; }
    int n = u5_uart_read_line(&rak, resp, resp_max, to_ms);
    if (n <= 0) { return -1; }
    if (strcmp(resp, cmd) == 0) {
        n = u5_uart_read_line(&rak, resp, resp_max, to_ms);
        if (n <= 0) { return -1; }
    }
    return n;
}

static bool rak_command_ok(const char *cmd, uint32_t to_ms)
{
    char resp[RAK_RESP_MAX];
    return rak_at(cmd, resp, sizeof(resp), to_ms) > 0 &&
           strcmp(resp, "OK") == 0;
}

bool rak_config_p2p_dts(uint32_t freq_hz, uint8_t sf, uint16_t bw_khz,
                        uint8_t power_dbm)
{
    char cmd[64];
    /* Interim fail-closed mirror of firmware/common/profiles/us-dts.json:
     * accept only the documented eight-channel plan and 500 kHz/SF8. Never
     * let a caller silently narrow the channel or invent power. */
    if (!rak_dts_params_valid(freq_hz, sf, bw_khz, power_dbm)) {
        return false;
    }
    /* RUI3: AT+NWM=0 selects P2P; AT+P2P=freq:sf:bw:cr:preamble:power */
    if (!rak_command_ok("AT+NWM=0", 1000)) { return false; }
    int n = snprintf(cmd, sizeof(cmd), "AT+P2P=%lu:%u:%u:1:8:%u",
                     (unsigned long)freq_hz, (unsigned)sf, (unsigned)bw_khz,
                     (unsigned)power_dbm);
    return n > 0 && (size_t)n < sizeof(cmd) && rak_command_ok(cmd, 1000);
}

int rak_psend(const uint8_t *payload, uint16_t len)
{
    if (!payload || !len || len > 240u) { return -1; }
    char cmd[16 + 240 * 2];
    int n = snprintf(cmd, sizeof(cmd), "AT+PSEND=");
    for (uint16_t i = 0; i < len; i++) {
        n += snprintf(cmd + n, sizeof(cmd) - (size_t)n, "%02X", payload[i]);
    }
    return rak_command_ok(cmd, 2000) ? (int)len : -1;
}

#else

bool rak_uart_init(void) { return false; }
int  rak_at(const char *c, char *r, uint16_t m, uint32_t t)
        { (void)c; (void)r; (void)m; (void)t; return -1; }
bool rak_config_p2p_dts(uint32_t f, uint8_t s, uint16_t b, uint8_t p)
        { (void)f; (void)s; (void)b; (void)p; return false; }
int  rak_psend(const uint8_t *p, uint16_t l) { (void)p; (void)l; return -1; }

#endif
