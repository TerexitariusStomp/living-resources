// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * EcoCell v3 STM32U575ZGTx scientific recorder.
 *
 * Two compile modes:
 *  - target build (make -C firmware/u5, -DSTM32U575xx): real HAL bring-up —
 *    clock tree, power-enable GPIOs, battery-safety sampling loop.
 *  - host check (-fsyntax-only without the device define): the same control
 *    contract compiles freestanding so tests can exercise it.
 */

#include <stdint.h>
#include <stdbool.h>

#if defined(STM32U575xx)
#include "stm32u5xx_hal.h"
#endif

typedef enum {
    U5_POWER_OFF = 0,
    U5_POWER_IDLE,
    U5_POWER_RECORDING,
    U5_POWER_SPOOLING,
    U5_POWER_FAULT,
} u5_power_state_t;

#include "power_sense.h"
#include "dbg_uart.h"
#include "rak_uart.h"
#include "gnss_lpuart.h"
#include "env_i2c.h"
#include "s3_link.h"
#include "pdm_adf.h"
#include "sd_spool.h"

static u5_power_state_t power_state = U5_POWER_IDLE;

static bool u5_battery_safe(const u5_power_sample_t *s)
{
    return s && !s->protection_cutoff && s->power_good &&
           s->vbat_mv >= 3000u && s->vbat_mv <= 4250u;
}

static void u5_set_high_power_rails(bool on)
{
#if defined(STM32U575xx)
    /* PA4 sensor rail, PA5 LoRa rail, PA6 camera rail.  PA7 is not
     * connected in v3.2; the S3 is on the always-on SYS rail.  TPS22918
     * load switches are active-high. */
    const uint32_t pins = GPIO_PIN_4 | GPIO_PIN_5 | GPIO_PIN_6;
    HAL_GPIO_WritePin(GPIOA, pins, on ? GPIO_PIN_SET : GPIO_PIN_RESET);
#else
    (void)on;
#endif
}

static void u5_flush_pending_records(void)
{
    /* Bring-up adapter: finish current audio block, write index/checkpoint. */
}

static u5_power_state_t u5_next_state(const u5_power_sample_t *sample)
{
    if (!u5_battery_safe(sample)) {
        u5_set_high_power_rails(false);
        u5_flush_pending_records();
        return U5_POWER_FAULT;
    }
    u5_set_high_power_rails(true);
    return sample->s3_keep_awake ? U5_POWER_SPOOLING : power_state;
}

#if defined(STM32U575xx)

static void SystemClock_Config(void)
{
    /* MSIS 4 MHz default for bring-up; PLL/160 MHz comes with the ADF/MDF
     * and SDMMC clock-tree work. ICACHE on for flash-resident code. */
    HAL_ICACHE_Enable();
}

static void power_gpio_init(void)
{
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_GPIOE_CLK_ENABLE();

    GPIO_InitTypeDef g = {0};
    g.Mode = GPIO_MODE_OUTPUT_PP;
    g.Pull = GPIO_NOPULL;
    g.Speed = GPIO_SPEED_FREQ_LOW;
    g.Pin = GPIO_PIN_4 | GPIO_PIN_5 | GPIO_PIN_6;
    HAL_GPIO_Init(GPIOA, &g);

    /* v3.2 has no firmware battery-cut switch. PB1 is power-good, PB10 is
     * the light interrupt, and PA7 is the charger status input. */
    g.Mode = GPIO_MODE_INPUT;
    g.Pin = GPIO_PIN_1 | GPIO_PIN_10;
    HAL_GPIO_Init(GPIOB, &g);
    g.Pin = GPIO_PIN_7;
    HAL_GPIO_Init(GPIOA, &g);

    u5_set_high_power_rails(false);
}

int main(void)
{
    HAL_Init();
    SystemClock_Config();
    power_gpio_init();
    (void)dbg_uart_init();
    (void)u5_power_sense_init();
    (void)rak_uart_init();
    (void)gnss_lpuart_init();
    (void)s3_link_init();
    (void)pdm_adf_init();
    (void)sd_spool_init();

    bool env_i2c_ready = false;
    for (;;) {
        u5_power_sample_t sample = {0};
        if (!u5_power_sense_sample(&sample)) {
            sample.protection_cutoff = true;  /* sense failure fails safe */
        }
        power_state = u5_next_state(&sample);
        if (!env_i2c_ready && power_state != U5_POWER_FAULT) {
            /* The shared RTC/environment bus pull-ups use SENSOR_3V3. */
            HAL_Delay(2);
            env_i2c_ready = env_i2c_init();
        }
        /* Bring-up adapters to land: PB0 PIR wake EXTI, LPUART1 GNSS NMEA
         * (PG7/PG8), USART1 RAK bearer (PA9/PA10), USART2 S3 link (PA2/PA3),
         * USART3 debug (PD8/PD9), ADF1 PE9/PE10 PDM mic, SDMMC1+FatFs,
         * I2C1 shared RTC/environment bus (PB8/PB9). The devices use
         * always-on SYS_3V3; the bus pull-ups are gated by SENSOR_3V3. */
        HAL_PWR_EnterSLEEPMode(PWR_MAINREGULATOR_ON, PWR_SLEEPENTRY_WFI);
    }
}

#else

int main(void)
{
    for (;;) {
        u5_power_sample_t sample = {0};
        power_state = u5_next_state(&sample);
        /* low-power wait/interrupt loop */
    }
}

#endif
