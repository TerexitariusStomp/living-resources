// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * I2C1 environmental head on PB8=SCL / PB9=SDA (AF4), 100 kHz.
 * SHT40-AD1B-R2 humidity/temp (0x44), HP203B baro/temp, BH1730FVC lux —
 * polled reads,
 * woken on the sensor-rail cadence set by the power scheduler.
 */

#include "env_i2c.h"

uint8_t sht40_crc8(const uint8_t data[2])
{
    uint8_t crc = 0xFFu;
    for (unsigned i = 0; i < 2u; ++i) {
        crc ^= data[i];
        for (unsigned bit = 0; bit < 8u; ++bit) {
            crc = (crc & 0x80u)
                ? (uint8_t)((crc << 1) ^ 0x31u)
                : (uint8_t)(crc << 1);
        }
    }
    return crc;
}

int32_t hp203b_decode20(uint8_t msb, uint8_t csb, uint8_t lsb)
{
    uint32_t raw = ((uint32_t)msb << 16) | ((uint32_t)csb << 8) | lsb;
    raw &= 0xFFFFFu;
    if (raw & 0x80000u) {
        return (int32_t)raw - 0x100000;
    }
    return (int32_t)raw;
}

uint16_t bh1730_lux_x10(uint16_t data0, uint16_t data1)
{
    /* Rohm two-channel approximation at reset defaults: gain x1,
     * TIMING=0xDA => 102.6 ms, so the gain/integration divisor is 1.
     * Coefficients are milli-lux per count; output is tenths of a lux. */
    int32_t a = 0, b = 0;
    if (!data0) { return 0; }
    if ((uint32_t)data1 * 100u < (uint32_t)data0 * 26u) {
        a = 1290; b = -2733;
    } else if ((uint32_t)data1 * 100u < (uint32_t)data0 * 55u) {
        a = 795; b = -859;
    } else if ((uint32_t)data1 * 100u < (uint32_t)data0 * 109u) {
        a = 510; b = -345;
    } else if ((uint32_t)data1 * 100u < (uint32_t)data0 * 213u) {
        a = 276; b = -130;
    } else {
        return 0;
    }
    int32_t milli_lux = a * (int32_t)data0 + b * (int32_t)data1;
    if (milli_lux <= 0) { return 0; }
    return (uint16_t)(milli_lux / 100);
}

#if defined(STM32U575xx)

#include "stm32u5xx_hal.h"

#define I2C_ADDR_SHT40   (0x44u << 1)
#define I2C_ADDR_HP203B  (0x76u << 1)
#define I2C_ADDR_BH1730  (0x29u << 1)
#define I2C_TIMEOUT_MS   25u

static I2C_HandleTypeDef env_i2c;

I2C_HandleTypeDef *env_i2c_handle(void)
{
    return &env_i2c;
}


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
    /* SHT40: 0xFD = high-precision measurement, then two CRC-protected words. */
    if (!temp_c100 || !rh_x100) { return false; }
    const uint8_t meas[1] = {0xFD};
    if (!i2c_wr(I2C_ADDR_SHT40, meas, 1)) { return false; }
    HAL_Delay(20);
    uint8_t d[6];
    if (!i2c_rd(I2C_ADDR_SHT40, d, 6)) { return false; }
    if (sht40_crc8(d) != d[2] || sht40_crc8(d + 3) != d[5]) {
        return false;
    }
    uint32_t t = ((uint32_t)d[0] << 8) | d[1];
    uint32_t rh = ((uint32_t)d[3] << 8) | d[4];
    int32_t tc = ((int32_t)t * 17500 / 65535) - 4500;
    int32_t rhc = (int32_t)rh * 12500 / 65535 - 600;
    if (rhc < 0) { rhc = 0; }
    if (rhc > 10000) { rhc = 10000; }
    *temp_c100 = (int16_t)tc;
    *rh_x100 = (uint16_t)rhc;
    return true;
}

bool hp203b_read(int32_t *press_pa, int16_t *temp_c100)
{
    /* HP203B: ADC_CVT 0x48 selects OSR=1024 and the pressure+temperature
     * channel. READ_PT 0x10 returns three temperature bytes followed by
     * three pressure bytes. Each value is a 20-bit two's-complement count
     * in hundredths: centi-degrees C for temperature and centi-mbar for
     * pressure. One centi-mbar is exactly one pascal, so the raw pressure
     * count is already Pa; the raw temperature count is already c100. */
    if (!press_pa || !temp_c100) { return false; }
    const uint8_t conv[1] = {0x48};
    if (!i2c_wr(I2C_ADDR_HP203B, conv, 1)) { return false; }
    HAL_Delay(40);
    const uint8_t read_pt[1] = {0x10};
    if (!i2c_wr(I2C_ADDR_HP203B, read_pt, 1)) { return false; }
    uint8_t d[6] = {0};
    if (!i2c_rd(I2C_ADDR_HP203B, d, 6)) { return false; }
    *temp_c100 = (int16_t)hp203b_decode20(d[0], d[1], d[2]);
    *press_pa = hp203b_decode20(d[3], d[4], d[5]);
    return true;
}

bool bh1730_read(uint16_t *lux_x10)
{
    /* BH1730FVC command bytes set bit 7 and carry the register number in
     * the low bits. Start continuous conversion with CONTROL=0x03 at the
     * reset-default x1 gain and 102.6 ms timing, require ADC_VALID, then
     * read DATA0 and DATA1 together and apply the two-channel lux fit. */
    if (!lux_x10) { return false; }
    const uint8_t on[2] = {0x80, 0x03};
    if (!i2c_wr(I2C_ADDR_BH1730, on, 2)) { return false; }
    HAL_Delay(180);
    const uint8_t control_reg[1] = {0x80};
    uint8_t control = 0;
    if (!i2c_wr(I2C_ADDR_BH1730, control_reg, 1) ||
        !i2c_rd(I2C_ADDR_BH1730, &control, 1) || !(control & 0x10u)) {
        return false;
    }
    const uint8_t data_reg[1] = {0x94};
    uint8_t d[4] = {0};
    if (!i2c_wr(I2C_ADDR_BH1730, data_reg, 1) ||
        !i2c_rd(I2C_ADDR_BH1730, d, 4)) {
        return false;
    }
    uint16_t data0 = (uint16_t)(d[0] | ((uint16_t)d[1] << 8));
    uint16_t data1 = (uint16_t)(d[2] | ((uint16_t)d[3] << 8));
    *lux_x10 = bh1730_lux_x10(data0, data1);
    return true;
}

#else

bool env_i2c_init(void) { return false; }
bool sht40_read(int16_t *t, uint16_t *h) { (void)t; (void)h; return false; }
bool hp203b_read(int32_t *p, int16_t *t) { (void)p; (void)t; return false; }
bool bh1730_read(uint16_t *l) { (void)l; return false; }

#endif
