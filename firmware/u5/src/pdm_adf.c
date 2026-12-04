// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * T5837 PDM microphone through the U5 ADF1 digital filter:
 * PE9 = ADF1_CCK0 (clock out to mic), PE10 = ADF1_SDI0 (data in), AF3.
 * CCK0 runs at ~3.072 MHz; a CIC decimation of 64 yields ~48 kHz PCM.
 * Polled acquisition — DMA double-buffering lands with the SD spool work.
 */

#include "pdm_adf.h"

#if defined(STM32U575xx)

#include "stm32u5xx_hal.h"

#define ADF_OUT_DIVIDER   16u   /* kernel clock / 16 -> ~3 MHz PDM clock */
#define ADF_CIC_DECIMATE  64u   /* -> ~48 kHz PCM */

static MDF_HandleTypeDef pdm_adf;
static MDF_FilterConfigTypeDef pdm_filter = {
    .DataSource = MDF_DATA_SOURCE_BSMX,
    .Delay = 0,
    .CicMode = MDF_ONE_FILTER_SINC4,
    .DecimationRatio = ADF_CIC_DECIMATE,
    .Offset = 0,
    .Gain = 0,
    .ReshapeFilter = { .Activation = ENABLE, .DecimationRatio = MDF_RSF_DECIMATION_RATIO_4 },
    .HighPassFilter = { .Activation = ENABLE, .CutOffFrequency = MDF_HPF_CUTOFF_0_000625FPCM },
    .Integrator = { .Activation = DISABLE, .Value = 4, .OutputDivision = MDF_INTEGRATOR_OUTPUT_NO_DIV },
    .SoundActivity = { .Activation = DISABLE },
    .AcquisitionMode = MDF_MODE_ASYNC_CONT,
    .FifoThreshold = MDF_FIFO_THRESHOLD_NOT_EMPTY,
    .DiscardSamples = 0,
    .Trigger = { .Source = 0, .Edge = 0 },
};

bool pdm_adf_init(void)
{
    __HAL_RCC_GPIOE_CLK_ENABLE();
    __HAL_RCC_ADF1_CLK_ENABLE();

    GPIO_InitTypeDef g = {0};
    g.Mode = GPIO_MODE_AF_PP;
    g.Pull = GPIO_NOPULL;
    g.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
    g.Alternate = GPIO_AF3_ADF1;
    g.Pin = GPIO_PIN_9 | GPIO_PIN_10;      /* CCK0 + SDI0 */
    HAL_GPIO_Init(GPIOE, &g);

    pdm_adf.Instance = ADF1_Filter0;
    pdm_adf.Init.CommonParam.InterleavedFilters = 0;
    pdm_adf.Init.CommonParam.ProcClockDivider = 1;
    pdm_adf.Init.CommonParam.OutputClock.Activation = ENABLE;
    pdm_adf.Init.CommonParam.OutputClock.Pins = MDF_OUTPUT_CLOCK_0;
    pdm_adf.Init.CommonParam.OutputClock.Divider = ADF_OUT_DIVIDER;
    pdm_adf.Init.CommonParam.OutputClock.Trigger.Activation = DISABLE;
    pdm_adf.Init.SerialInterface.Activation = ENABLE;
    pdm_adf.Init.SerialInterface.Mode = MDF_SITF_NORMAL_SPI_MODE;
    pdm_adf.Init.SerialInterface.ClockSource = MDF_SITF_CCK0_SOURCE;
    pdm_adf.Init.SerialInterface.Threshold = 31;
    pdm_adf.Init.FilterBistream = MDF_BITSTREAM0_RISING;
    return HAL_MDF_Init(&pdm_adf) == HAL_OK;
}

bool pdm_adf_start(void)
{
    return HAL_MDF_AcqStart(&pdm_adf, &pdm_filter) == HAL_OK;
}

bool pdm_adf_read(int32_t *sample, uint32_t to_ms)
{
    if (!sample) { return false; }
    if (HAL_MDF_PollForAcq(&pdm_adf, to_ms) != HAL_OK) { return false; }
    return HAL_MDF_GetAcqValue(&pdm_adf, sample) == HAL_OK;
}

void pdm_adf_stop(void)
{
    (void)HAL_MDF_AcqStop(&pdm_adf);
}

#else

bool pdm_adf_init(void) { return false; }
bool pdm_adf_start(void) { return false; }
bool pdm_adf_read(int32_t *s, uint32_t t) { (void)s; (void)t; return false; }
void pdm_adf_stop(void) {}

#endif
