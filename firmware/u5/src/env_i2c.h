// SPDX-License-Identifier: AGPL-3.0-or-later
/* I2C1 environmental head: SHT40 (0x44), HP203B (0x76), BH1730FVC (0x29). */
#ifndef ECOCELL_U5_ENV_I2C_H
#define ECOCELL_U5_ENV_I2C_H

#include <stdbool.h>
#include <stdint.h>

bool env_i2c_init(void);
uint8_t sht40_crc8(const uint8_t data[2]);
int32_t hp203b_decode20(uint8_t msb, uint8_t csb, uint8_t lsb);
uint16_t bh1730_lux_x10(uint16_t data0, uint16_t data1);
bool sht40_read(int16_t *temp_c100, uint16_t *rh_x100);
bool hp203b_read(int32_t *press_pa, int16_t *temp_c100);
bool bh1730_read(uint16_t *lux_x10);

#endif
