// SPDX-License-Identifier: AGPL-3.0-or-later
#include "rak_session.h"

#if defined(STM32U575xx)

#include "rak_uart.h"
#include "v3_frame.h"
#include "stm32u5xx_hal.h"

/* First channel of the fail-closed US DTS plan; the validator rejects
 * anything outside the documented eight channels anyway. */
#define BEACON_FREQ_HZ   903000000u
#define BEACON_SF        8u
#define BEACON_BW_KHZ    500u
#define BEACON_POWER_DBM 14u   /* mid-range for engineering validation */

static bool rak_configured;

static void rak_rail(bool on)
{
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, on ? GPIO_PIN_SET : GPIO_PIN_RESET);
}

bool rak_session_beacon(const uint8_t *payload, uint16_t len)
{
    if (!payload || !len) { return false; }
    rak_rail(true);
    HAL_Delay(1200);   /* RUI3 boot before AT accepts commands */
    bool ok = rak_uart_init();
    if (ok && !rak_configured) {
        ok = rak_config_p2p_dts(BEACON_FREQ_HZ, BEACON_SF, BEACON_BW_KHZ,
                                BEACON_POWER_DBM);
        rak_configured = ok;
    }
    if (ok) {
        ok = rak_psend(payload, len) == (int)len;
    }
    rak_rail(false);
    return ok;
}

bool rak_session_beacon_record(uint8_t kind, const uint8_t *payload,
                               uint16_t len)
{
    if (!payload || !len || len > 230u) { return false; }
    uint8_t frame[3 + 230 + 2];
    frame[0] = kind;
    frame[1] = (uint8_t)(len & 0xffu);
    frame[2] = (uint8_t)(len >> 8);
    for (uint16_t i = 0; i < len; i++) { frame[3 + i] = payload[i]; }
    uint16_t crc = v3_frame_crc16(frame, (uint32_t)(3 + len));
    frame[3 + len] = (uint8_t)(crc & 0xffu);
    frame[3 + len + 1] = (uint8_t)(crc >> 8);
    return rak_session_beacon(frame, (uint16_t)(3 + len + 2));
}

#else

bool rak_session_beacon_record(uint8_t k, const uint8_t *p, uint16_t l)
{
    (void)k; (void)p; (void)l;
    return false;
}

bool rak_session_beacon(const uint8_t *p, uint16_t l)
{
    (void)p; (void)l;
    return false;
}

#endif
