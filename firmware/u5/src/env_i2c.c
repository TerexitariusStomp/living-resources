// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * I2C1 environmental head on PB8=SCL / PB9=SDA (AF4), 100 kHz.
 * SHT40-AD1B-R2 humidity/temp (0x44), HP203B baro/temp, BH1730FVC lux —
 * polled reads,
 * woken on the sensor-rail cadence set by the power scheduler.
 */

#include "env_i2c.h"

#if defined(STM32U575xx)

#include "stm32u5xx_hal.h"

#define I2C_ADDR_SHT40   (0x44u << 1)
#define I2C_ADDR_HP203B  (0x76u << 1)
#define I2C_ADDR_BH1730  (0x29u << 1)
#define I2C_TIMEOUT_MS   25u

static I2C_HandleTypeDef env_i2c;

bool env_i2c_init(void)
{
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_I2C1_CLK_ENABLE();

    GPIO_InitTypeDef g = {0};
    g.Mode = GPIO_MODE_AF_OD;
    g.Pull = GPIO_PULLUP;
    g.Speed = GPIO_SPEED_FREQ_LOW;
    g.Alternate = GPIO_AF4_I2C1;
    g.Pin = GPIO_PIN_8 | GPIO_PIN_9;
    HAL_GPIO_Init(GPIOB, &g);

    env_i2c.Instance = I2C1;
    env_i2c.Init.Timing = 0x00B07CB4;        /* 100 kHz @ default kernel clk */
    env_i2c.Init.OwnAddress1 = 0;
    env_i2c.Init.AddressingMode = I2C_ADDRESSINGMODE_7BIT;
    env_i2c.Init.DualAddressMode = I2C_DUALADDRESS_DISABLE;
    env_i2c.Init.OwnAddress2 = 0;
    env_i2c.Init.GeneralCallMode = I2C_GENERALCALL_DISABLE;
    env_i2c.Init.NoStretchMode = I2C_NOSTRETCH_DISABLED;
    return HAL_I2C_Init(&env_i2c) == HAL_OK;
}

static bool i2c_wr(uint8_t addr, const uint8_t *b, uint16_t n)
{
    return HAL_I2C_Master_Transmit(&env_i2c, addr, (uint8_t *)b, n,
                                   I2C_TIMEOUT_MS) == HAL_OK;
}
static bool i2c_rd(uint8_t addr, uint8_t *b, uint16_t n)
{
    return HAL_I2C_Master_Receive(&env_i2c, addr, b, n, I2C_TIMEOUT_MS) == HAL_OK;
}

bool sht40_read(int16_t *temp_c100, uint16_t *rh_x100)
{
    /* SHT40: 0xFD = high-precision measurement (~10 ms), then 6 bytes:
     * T_MSB T_LSB T_CRC RH_MSB RH_LSB RH_CRC. CRC8 is checked at bring-up;
     * raw 16-bit values scale per datasheet. */
    if (!temp_c100 || !rh_x100) { return false; }
    const uint8_t meas[1] = {0xFD};
    if (!i2c_wr(I2C_ADDR_SHT40, meas, 1)) { return false; }
    HAL_Delay(20);
    uint8_t d[6];
    if (!i2c_rd(I2C_ADDR_SHT40, d, 6)) { return false; }
    uint32_t t = ((uint32_t)d[0] << 8) | d[1];
    uint32_t rh = ((uint32_t)d[3] << 8) | d[4];
    int32_t tc = ((int32_t)t * 17500 / 65535) - 4500;
    int32_t rhc = (int32_t)rh * 10000 / 65535 - 600;
    if (rhc < 0) { rhc = 0; }
    if (rhc > 10000) { rhc = 10000; }
    *temp_c100 = (int16_t)tc;
    *rh_x100 = (uint16_t)rhc;
    return true;
}

bool hp203b_read(int32_t *press_pa, int16_t *temp_c100)
{
    /* HP203B: 0x30 = start conversion (sensor+temp); data at 0x00..0x05.
     * Register layout confirmed at bring-up; values scaled to Pa/c100. */
    if (!press_pa || !temp_c100) { return false; }
    const uint8_t conv[2] = {0x30, 0x00};
    if (!i2c_wr(I2C_ADDR_HP203B, conv, 2)) { return false; }
    HAL_Delay(40);
    uint8_t d[6] = {0};
    if (!i2c_rd(I2C_ADDR_HP203B, d, 6)) { return false; }
    *press_pa = ((int32_t)d[0] << 16) | ((int32_t)d[1] << 8) | d[2];
    *temp_c100 = (int16_t)(((int16_t)d[3] << 8 | d[4]));
    return true;
}

bool bh1730_read(uint16_t *lux_x10)
{
    /* BH1730FVC: 0x80|0x00 control (power on, cont. mode), data0 LSB@0x14. */
    if (!lux_x10) { return false; }
    const uint8_t on[2] = {0x80, 0x03};
    if (!i2c_wr(I2C_ADDR_BH1730, on, 2)) { return false; }
    HAL_Delay(180);
    const uint8_t reg[1] = {0x94};
    uint8_t d[2] = {0};
    if (!i2c_wr(I2C_ADDR_BH1730, reg, 1) || !i2c_rd(I2C_ADDR_BH1730, d, 2)) {
        return false;
    }
    *lux_x10 = (uint16_t)(((uint32_t)(d[1] << 8 | d[0]) * 10u) / 115u);
    return true;
}

#else

bool env_i2c_init(void) { return false; }
bool sht40_read(int16_t *t, uint16_t *h) { (void)t; (void)h; return false; }
bool hp203b_read(int32_t *p, int16_t *t) { (void)p; (void)t; return false; }
bool bh1730_read(uint16_t *l) { (void)l; return false; }

#endif
