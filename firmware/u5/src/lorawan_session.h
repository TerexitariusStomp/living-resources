// SPDX-License-Identifier: AGPL-3.0-or-later
/* RAK3172 LoRaWAN session: OTAA join with provisioned keys, confirmed
 * uplink of framed records. The RAK3172 implements the entire LoRaWAN
 * stack in-module (RUI3) — no stack adoption needed, this is a thin AT
 * orchestration seam per the <=5% rule. Keys are parameters, never
 * constants: provisioning supplies them at bench time and nothing here
 * persists or prints them. Until provisioning lands this path is dead
 * code by design — it compiles, it host-links, and it cannot transmit
 * because no keys exist. */
#ifndef ECOCELL_U5_LORAWAN_SESSION_H
#define ECOCELL_U5_LORAWAN_SESSION_H

#include <stdbool.h>
#include <stdint.h>

/* Configure the module for OTAA in the given band string (RUI3 syntax,
 * e.g. "8" for US915 sub-band 2) and join. Keys are hex strings exactly
 * as RUI3 AT+SET_CONFIG expects: deveui/appeui 16 hex chars, appkey 32.
 * Returns true only when the network accepts the join. */
bool lorawan_join(const char *deveui, const char *appeui, const char *appkey,
                  uint8_t subband);

/* Send one framed record as a confirmed uplink on port 2. Returns true
 * on network ACK — unconfirmed loss is otherwise invisible and health
 * beacons are exactly the signal that must not silently drop. */
bool lorawan_send_confirmed(const uint8_t *frame, uint16_t len);

#endif
