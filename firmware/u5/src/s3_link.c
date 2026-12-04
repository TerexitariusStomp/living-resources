// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * U5->S3 framed transport on USART2 (PA2/PA3, AF7, 115200).
 * Wire format: 0xA5 'V3' kind len16 payload crc16 — the same CRC16 as
 * firmware/common/c/v3_frame.c so host tests cover the on-wire path.
 */

#include "s3_link.h"

#include <string.h>
#include "v3_frame.h"

#if defined(STM32U575xx)
#include "uartx.h"
static u5_uart_t link;
#endif

#define S3_LINK_MAGIC0 0xA5u
#define S3_LINK_MAX_PAYLOAD 240u
#define S3_LINK_MAGIC1 '3'

bool s3_link_init(void)
{
#if defined(STM32U575xx)
    return u5_uart_init(&link, USART2, 115200,
                        GPIOA, GPIO_PIN_2, GPIOA, GPIO_PIN_3,
                        GPIO_AF7_USART2);
#else
    return false;
#endif
}

int s3_link_send(uint8_t kind, const uint8_t *payload, uint16_t len)
{
    if (len > S3_LINK_MAX_PAYLOAD) { return -1; }
    uint8_t buf[S3_LINK_MAX_PAYLOAD + 8];
    uint16_t crc = v3_frame_crc16(payload, len);
    buf[0] = S3_LINK_MAGIC0;
    buf[1] = S3_LINK_MAGIC1;
    buf[2] = kind;
    buf[3] = (uint8_t)(len & 0xFF);
    buf[4] = (uint8_t)(len >> 8);
    if (len) { memcpy(buf + 5, payload, len); }
    buf[5 + len] = (uint8_t)(crc & 0xFF);
    buf[6 + len] = (uint8_t)(crc >> 8);
#if defined(STM32U575xx)
    return u5_uart_write(&link, buf, (uint16_t)(len + 7), 100);
#else
    (void)buf;
    return (int)(len + 7);
#endif
}

int s3_link_read_frame(uint8_t *buf, uint16_t max, uint32_t to_ms)
{
#if defined(STM32U575xx)
    uint8_t h[5];
    for (;;) {
        if (HAL_UART_Receive(&link.handle, h, 1, to_ms) != HAL_OK) { return -1; }
        if (h[0] != S3_LINK_MAGIC0) { continue; }
        if (HAL_UART_Receive(&link.handle, h + 1, 4, to_ms) != HAL_OK) { return -1; }
        if (h[1] == S3_LINK_MAGIC1) { break; }
    }
    uint16_t len = (uint16_t)(h[3] | (h[4] << 8));
    if (len > S3_LINK_MAX_PAYLOAD || len + 2 > max) { return -2; }
    if (HAL_UART_Receive(&link.handle, buf, (uint16_t)(len + 2), to_ms) != HAL_OK) {
        return -1;
    }
    uint16_t crc = v3_frame_crc16(buf, len);
    if ((buf[len] | (buf[len + 1] << 8)) != crc) { return -3; }
    return (int)len;
#else
    (void)buf; (void)max; (void)to_ms;
    return -1;
#endif
}
