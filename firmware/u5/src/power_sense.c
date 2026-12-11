// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * EcoCell v3 U5 battery/power-path sense driver.
 * PC4 = VBAT_ADC (ADC1_IN13), PC5 = IBUS_ADC (ADC1_IN14) per PIN-MAP.csv.
 * Polled conversions are sufficient: the safety loop samples on a slow
 * cadence and sleeps between reads.
 */

#include "power_sense.h"

#if defined(STM32U575xx)

#include "stm32u5xx_hal.h"

#define VBAT_ADC_CHANNEL   ADC_CHANNEL_13   /* PC4 */
#define IBUS_ADC_CHANNEL   ADC_CHANNEL_14   /* PC5 */
#define VBAT_DIVIDER_X2    2u               /* 100k/100k divider */
#define INA180_GAIN_MV_PER_V 200u           /* INA180A4 */
#define SHUNT_MILLIOHM     20u

static ADC_HandleTypeDef u5_adc;

bool u5_power_sense_init(void)
{
    __HAL_RCC_GPIOC_CLK_ENABLE();
    __HAL_RCC_ADC12_CLK_ENABLE();

    GPIO_InitTypeDef g = {0};
    g.Mode = GPIO_MODE_ANALOG;
    g.Pull = GPIO_NOPULL;
    g.Pin = GPIO_PIN_4 | GPIO_PIN_5;
    HAL_GPIO_Init(GPIOC, &g);

    /* Status inputs are externally pulled open-drain signals per PIN-MAP:
     * PA7 CHG_STAT, PB1 PWR_PG, PB10 LIGHT_INT. Configure them explicitly;
     * otherwise their reads are floating input-state accidents. */
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    g.Mode = GPIO_MODE_INPUT;
    g.Pull = GPIO_NOPULL;
    g.Speed = GPIO_SPEED_FREQ_LOW;
    g.Alternate = 0;
    g.Pin = GPIO_PIN_7;
    HAL_GPIO_Init(GPIOA, &g);
    g.Pin = GPIO_PIN_1 | GPIO_PIN_10;
    HAL_GPIO_Init(GPIOB, &g);

    u5_adc.Instance = ADC1;
    u5_adc.Init.ClockPrescaler = ADC_CLOCK_ASYNC_DIV4;
    u5_adc.Init.Resolution = ADC_RESOLUTION_12B;
    u5_adc.Init.DataAlign = ADC_DATAALIGN_RIGHT;
    u5_adc.Init.ScanConvMode = ADC_SCAN_DISABLE;
    u5_adc.Init.EOCSelection = ADC_EOC_SINGLE_CONV;
    u5_adc.Init.LowPowerAutoWait = DISABLE;
    u5_adc.Init.ContinuousConvMode = DISABLE;
    u5_adc.Init.NbrOfConversion = 1;
    u5_adc.Init.DiscontinuousConvMode = DISABLE;
    u5_adc.Init.ExternalTrigConv = ADC_SOFTWARE_START;
    u5_adc.Init.ExternalTrigConvEdge = ADC_EXTERNALTRIGCONVEDGE_NONE;
    u5_adc.Init.DMAContinuousRequests = DISABLE;
    u5_adc.Init.TriggerFrequencyMode = ADC_TRIGGER_FREQ_HIGH;
    u5_adc.Init.Overrun = ADC_OVR_DATA_OVERWRITTEN;
    u5_adc.Init.OversamplingMode = DISABLE;
    u5_adc.Init.LeftBitShift = ADC_LEFTBITSHIFT_NONE;
    u5_adc.Init.ConversionDataManagement = ADC_CONVERSIONDATA_DR;
    if (HAL_ADC_Init(&u5_adc) != HAL_OK) {
        return false;
    }
    return HAL_ADCEx_Calibration_Start(&u5_adc, ADC_CALIB_OFFSET,
                                       ADC_SINGLE_ENDED) == HAL_OK;
}

static uint16_t adc_read_counts(uint32_t channel)
{
    ADC_ChannelConfTypeDef c = {0};
    c.Channel = channel;
    c.Rank = ADC_REGULAR_RANK_1;
    c.SamplingTime = ADC_SAMPLETIME_391CYCLES;
    c.SingleDiff = ADC_SINGLE_ENDED;
    c.OffsetNumber = ADC_OFFSET_NONE;
    if (HAL_ADC_ConfigChannel(&u5_adc, &c) != HAL_OK ||
        HAL_ADC_Start(&u5_adc) != HAL_OK ||
        HAL_ADC_PollForConversion(&u5_adc, 10) != HAL_OK) {
        return 0xffff;
    }
    return (uint16_t)HAL_ADC_GetValue(&u5_adc);
}

bool u5_power_sense_sample(u5_power_sample_t *s)
{
    if (!s) {
        return false;
    }
    uint16_t vbat = adc_read_counts(VBAT_ADC_CHANNEL);
    uint16_t ibus = adc_read_counts(IBUS_ADC_CHANNEL);
    if (vbat == 0xffff || ibus == 0xffff) {
        return false;
    }
    /* 12-bit, VREF+ = 3.3 V rail. */
    uint32_t v_mv = ((uint32_t)vbat * 3300u) / 4095u;
    s->vbat_mv = (uint16_t)(v_mv * VBAT_DIVIDER_X2);
    uint32_t i_mv = ((uint32_t)ibus * 3300u) / 4095u;
    /* INA180A4 is unidirectional: Vout = I * 20mR * 200, so 4mV/mA.
     * v3.2 protection cutoff is autonomous hardware and is not directly
     * visible here; a collapsed battery/rail is detected through the ADC and
     * power-good input instead. */
    s->ibus_ma = (int16_t)((int32_t)i_mv * 1000 /
                           ((int32_t)SHUNT_MILLIOHM * INA180_GAIN_MV_PER_V));
    s->power_good = HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_1) == GPIO_PIN_SET;
    s->charge_active = HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_7) == GPIO_PIN_RESET;
    s->light_int_asserted = HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_10) == GPIO_PIN_RESET;
    s->protection_cutoff = false;
    return true;
}

#else

bool u5_power_sense_init(void) { return false; }
bool u5_power_sense_sample(u5_power_sample_t *s) { (void)s; return false; }

#endif
