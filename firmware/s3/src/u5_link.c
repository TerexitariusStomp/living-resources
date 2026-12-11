// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * U5 link on UART1. The board net named U5_S3_TX lands on GPIO41, so
 * GPIO41 is RX here; U5_S3_RX lands on GPIO42, so GPIO42 is TX. Frame:
 * A5 '4' <kind> <len:u16> <payload> <crc16> —
 * identical wire format to the U5-side s3_link.c so either end can
 * originate.
 */

#include "u5_link.h"

#include "driver/uart.h"
#include "v3_frame.h"

#define U5_UART       UART_NUM_1
#define U5_TX_GPIO    42
#define U5_RX_GPIO    41
#define U5_BAUD       115200
#define U5_MAGIC0     0xA5u
#define U5_MAGIC1     '4'

static int uart_read(uint8_t *b, uint32_t n, uint32_t to_ms)
{
    int got = uart_read_bytes(U5_UART, b, n, pdMS_TO_TICKS(to_ms));
    return got == (int)n ? 0 : -1;
}

static bool driver_installed;

bool u5_link_init(void)
{
    uart_config_t c = {
        .baud_rate = U5_BAUD,
        .data_bits = UART_DATA_8_BITS,
        .parity = UART_PARITY_DISABLE,
        .stop_bits = UART_STOP_BITS_1,
        .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
        .source_clk = UART_SCLK_DEFAULT,
    };
    if (!driver_installed) {
        if (uart_driver_install(U5_UART, 2048, 512, 0, NULL, 0) != ESP_OK) {
            return false;
        }
        driver_installed = true;
    }
    if (uart_param_config(U5_UART, &c) != ESP_OK) { return false; }
    return uart_set_pin(U5_UART, U5_TX_GPIO, U5_RX_GPIO,
                        UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE) == ESP_OK;
}

int u5_link_recv(uint8_t *kind, uint8_t *payload, uint32_t max,
                 uint32_t to_ms)
{
    if (!kind || !payload) { return -1; }
    uint8_t hdr[5];
    for (;;) {                                  /* resync on magic */
        uint8_t b;
        if (uart_read(&b, 1, to_ms) != 0) { return 0; }
        if (b != U5_MAGIC0) { continue; }
        if (uart_read(&b, 1, to_ms) != 0) { return 0; }
        if (b == U5_MAGIC1) { break; }
    }
    if (uart_read(hdr, 3, to_ms) != 0) { return -1; } /* kind + len16 */
    *kind = hdr[0];
    uint16_t len = (uint16_t)hdr[1] | ((uint16_t)hdr[2] << 8);
    if (len > U5_LINK_MAX_PAYLOAD || len > max) { return -1; }
    uint8_t crc[2];
    if (uart_read(payload, len, to_ms) != 0 ||
        uart_read(crc, 2, to_ms) != 0) { return -1; }
    uint16_t want = (uint16_t)crc[0] | ((uint16_t)crc[1] << 8);
    return want == v3_link_crc16(*kind, len, payload) ? (int)len : -1;
}

int u5_link_send(uint8_t ftype, const uint8_t *payload, uint32_t len)
{
    if (len > U5_LINK_MAX_PAYLOAD || (len && !payload)) { return -1; }
    uint8_t hdr[5] = { U5_MAGIC0, U5_MAGIC1, ftype,
                       (uint8_t)(len & 0xFF), (uint8_t)(len >> 8) };
    uint16_t crc = v3_link_crc16(ftype, (uint16_t)len, payload);
    uint8_t tail[2] = { (uint8_t)(crc & 0xFF), (uint8_t)(crc >> 8) };
    if (uart_write_bytes(U5_UART, hdr, sizeof(hdr)) != (int)sizeof(hdr) ||
        (len && uart_write_bytes(U5_UART, payload, len) != (int)len) ||
        uart_write_bytes(U5_UART, tail, sizeof(tail)) != (int)sizeof(tail)) {
        return -1;
    }
    return uart_wait_tx_done(U5_UART, pdMS_TO_TICKS(100)) == ESP_OK
           ? (int)len : -1;
}
