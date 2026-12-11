// SPDX-License-Identifier: AGPL-3.0-or-later
#include "lorawan_session.h"

#if defined(STM32U575xx)

#include <stdio.h>
#include <string.h>

#include "rak_uart.h"
#include "stm32u5xx_hal.h"

static bool hex_len(const char *s, unsigned want)
{
    if (!s) { return false; }
    unsigned n = 0;
    for (; s[n]; n++) {
        char c = s[n];
        bool hex = (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') ||
                   (c >= 'A' && c <= 'F');
        if (!hex) { return false; }
    }
    return n == want;
}

bool lorawan_join(const char *deveui, const char *appeui, const char *appkey,
                  uint8_t subband)
{
    if (!hex_len(deveui, 16) || !hex_len(appeui, 16) ||
        !hex_len(appkey, 32) || !subband || subband > 8u) {
        return false;
    }
    char cmd[80];
    char resp[128];
    /* RUI3: LoRaWAN mode, OTAA, then keys, then join. Every step must
     * acknowledge; a join is only real when the module says so. */
    if (rak_at("AT+NWM=1", resp, sizeof(resp), 1000) <= 0) { return false; }
    struct { const char *fmt; const char *val; } steps[] = {
        { "AT+DEVEUI=%s", deveui },
        { "AT+APPEUI=%s", appeui },
        { "AT+APPKEY=%s", appkey },
    };
    for (unsigned i = 0; i < sizeof(steps) / sizeof(steps[0]); i++) {
        int n = snprintf(cmd, sizeof(cmd), steps[i].fmt, steps[i].val);
        if (n <= 0 || (size_t)n >= sizeof(cmd) ||
            rak_at(cmd, resp, sizeof(resp), 1000) <= 0) {
            return false;
        }
    }
    /* RUI3 regional band index: US915 is index 5 per the RUI3 AT manual.
     * The channel mask selects the sub-band within it: sub-band 2
     * (channels 8-15, the TTN US default) is mask 0002. Both values are
     * exactly the kind of detail the bench provisioning procedure must
     * confirm against the live module — they are isolated here so the
     * correction is a one-line change, and join failure is loud rather
     * than silent. */
    if (snprintf(cmd, sizeof(cmd), "AT+BAND=5") > 0 &&
        rak_at(cmd, resp, sizeof(resp), 1000) <= 0) {
        return false;
    }
    if (snprintf(cmd, sizeof(cmd), "AT+MASK=%04X",
                 1u << (subband - 1u)) > 0 &&
        rak_at(cmd, resp, sizeof(resp), 1000) <= 0) {
        return false;
    }
    if (rak_at("AT+JOIN=1:0:10:8", resp, sizeof(resp), 15000) <= 0) {
        return false;
    }
    return strstr(resp, "OK") != 0 || strstr(resp, "JOINED") != 0;
}

bool lorawan_send_confirmed(const uint8_t *frame, uint16_t len)
{
    if (!frame || !len || len > 100u) { return false; }
    char cmd[32 + 100 * 2];
    int n = snprintf(cmd, sizeof(cmd), "AT+SEND=2:");
    for (uint16_t i = 0; i < len && n > 0; i++) {
        n += snprintf(cmd + n, sizeof(cmd) - (size_t)n, "%02X", frame[i]);
    }
    char resp[128];
    if (n <= 0 || rak_at(cmd, resp, sizeof(resp), 8000) <= 0) { return false; }
    return strstr(resp, "OK") != 0;
}

#else

bool lorawan_join(const char *d, const char *ae, const char *ak, uint8_t sb)
{
    (void)d; (void)ae; (void)ak; (void)sb;
    return false;
}
bool lorawan_send_confirmed(const uint8_t *f, uint16_t l)
{
    (void)f; (void)l;
    return false;
}

#endif
