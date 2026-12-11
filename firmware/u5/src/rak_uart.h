// SPDX-License-Identifier: AGPL-3.0-or-later
/* RAK3172-T RUI3 AT control port over USART1 (PA9/PA10 with USART TX/RX pin swap, 115200). */
#ifndef ECOCELL_U5_RAK_UART_H
#define ECOCELL_U5_RAK_UART_H

#include <stdbool.h>
#include <stdint.h>

bool rak_uart_init(void);
int  rak_at(const char *cmd, char *resp, uint16_t resp_max, uint32_t to_ms);
bool rak_dts_params_valid(uint32_t freq_hz, uint8_t sf, uint16_t bw_khz, uint8_t power_dbm);
bool rak_config_p2p_dts(uint32_t freq_hz, uint8_t sf, uint16_t bw_khz, uint8_t power_dbm);
int  rak_psend(const uint8_t *payload, uint16_t len);

#endif
