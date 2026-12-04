// SPDX-License-Identifier: AGPL-3.0-or-later
/* RAK3172-TE RUI3 AT bearer over USART1 (PA9 TX / PA10 RX, 115200). */
#ifndef ECOCELL_U5_RAK_UART_H
#define ECOCELL_U5_RAK_UART_H

#include <stdbool.h>
#include <stdint.h>

bool rak_uart_init(void);
int  rak_at(const char *cmd, char *resp, uint16_t resp_max, uint32_t to_ms);
bool rak_config_p2p_dts(uint32_t freq_hz, uint8_t sf, uint16_t bw_khz);
int  rak_psend(const uint8_t *payload, uint16_t len);

#endif
