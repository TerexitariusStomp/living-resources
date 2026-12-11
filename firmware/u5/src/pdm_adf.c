// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * SPH0641LU4H-1 PDM microphone through the U5 ADF1 digital filter:
 * PE9 = ADF1_CCK0 (clock out to mic), PE10 = ADF1_SDI0 (data in), AF3.
 * CCK0 runs at ~3.072 MHz; a CIC decimation of 64 yields ~48 kHz PCM.
 * MK1 SELECT is grounded: the microphone asserts DATA on the falling clock
 * edge and the host latches it on the rising edge, matching
 * MDF_BITSTREAM0_RISING below.
 *
 * Two acquisition modes: polled single-sample (bring-up/debug) and
 * circular DMA through LPDMA1 linked-list mode, ported from the
 * STMicroelectronics ADF_AudioSoundDetector reference example
 * (STM32CubeU5, BSD-3-Clause — see firmware/ADOPTED-OSS.md).
 */

#include "pdm_adf.h"

#if defined(STM32U575xx)

#include "stm32u5xx_hal.h"

#include <string.h>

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

/* ---- circular DMA acquisition --------------------------------------
 * Ported from the ST reference: LPDMA1 channel 0 in circular linked-list
 * mode, one linear node, peripheral-to-memory word transfers. Two halves
 * of PDM_DMA_HALF_SAMPLES each; at ~48 kHz a half period is ~85 ms, the
 * consumer's hard deadline. */

#define PDM_DMA_HALF_SAMPLES 4096u
#define PDM_DMA_WORDS        (2u * PDM_DMA_HALF_SAMPLES)

static int32_t pdm_dma_buf[PDM_DMA_WORDS];
static DMA_HandleTypeDef pdm_hdma;
static DMA_NodeTypeDef pdm_node;
static DMA_QListTypeDef pdm_queue;
static volatile bool pdm_half_ready;
static volatile bool pdm_full_ready;
static volatile uint32_t pdm_overruns;

void LPDMA1_Channel0_IRQHandler(void)
{
    HAL_DMA_IRQHandler(&pdm_hdma);
}

void HAL_MDF_AcqHalfCpltCallback(MDF_HandleTypeDef *hmdf)
{
    (void)hmdf;
    if (pdm_half_ready) { pdm_overruns++; }
    pdm_half_ready = true;
}

void HAL_MDF_AcqCpltCallback(MDF_HandleTypeDef *hmdf)
{
    (void)hmdf;
    if (pdm_full_ready) { pdm_overruns++; }
    pdm_full_ready = true;
}

static bool pdm_lpdma_init(void)
{
    __HAL_RCC_LPDMA1_CLK_ENABLE();

    pdm_hdma.Instance = LPDMA1_Channel0;
    pdm_hdma.InitLinkedList.Priority = DMA_LOW_PRIORITY_HIGH_WEIGHT;
    pdm_hdma.InitLinkedList.LinkStepMode = DMA_LSM_FULL_EXECUTION;
    pdm_hdma.InitLinkedList.LinkAllocatedPort = DMA_LINK_ALLOCATED_PORT1;
    pdm_hdma.InitLinkedList.TransferEventMode = DMA_TCEM_LAST_LL_ITEM_TRANSFER;
    pdm_hdma.InitLinkedList.LinkedListMode = DMA_LINKEDLIST_CIRCULAR;
    if (HAL_DMAEx_List_Init(&pdm_hdma) != HAL_OK ||
        HAL_DMA_ConfigChannelAttributes(&pdm_hdma, DMA_CHANNEL_NPRIV) != HAL_OK) {
        return false;
    }

    DMA_NodeConfTypeDef node_conf = {0};
    node_conf.NodeType = DMA_LPDMA_LINEAR_NODE;
    node_conf.Init.Request = LPDMA1_REQUEST_ADF1_FLT0;
    node_conf.Init.BlkHWRequest = DMA_BREQ_SINGLE_BURST;
    node_conf.Init.Direction = DMA_PERIPH_TO_MEMORY;
    node_conf.Init.SrcInc = DMA_SINC_FIXED;
    node_conf.Init.DestInc = DMA_DINC_INCREMENTED;
    node_conf.Init.SrcDataWidth = DMA_SRC_DATAWIDTH_WORD;
    node_conf.Init.DestDataWidth = DMA_DEST_DATAWIDTH_WORD;
    node_conf.Init.TransferEventMode = DMA_TCEM_BLOCK_TRANSFER;
    node_conf.Init.Mode = DMA_NORMAL;
    node_conf.TriggerConfig.TriggerPolarity = DMA_TRIG_POLARITY_MASKED;
    node_conf.DataHandlingConfig.DataExchange = DMA_EXCHANGE_NONE;
    node_conf.DataHandlingConfig.DataAlignment = DMA_DATA_RIGHTALIGN_ZEROPADDED;
    if (HAL_DMAEx_List_BuildNode(&node_conf, &pdm_node) != HAL_OK ||
        HAL_DMAEx_List_InsertNode_Tail(&pdm_queue, &pdm_node) != HAL_OK ||
        HAL_DMAEx_List_SetCircularMode(&pdm_queue) != HAL_OK ||
        HAL_DMAEx_List_LinkQ(&pdm_hdma, &pdm_queue) != HAL_OK) {
        return false;
    }
    __HAL_LINKDMA(&pdm_adf, hdma, pdm_hdma);

    HAL_NVIC_SetPriority(LPDMA1_Channel0_IRQn, 2, 0);
    HAL_NVIC_EnableIRQ(LPDMA1_Channel0_IRQn);
    return true;
}

bool pdm_adf_start_dma(void)
{
    if (!pdm_lpdma_init()) { return false; }
    MDF_DmaConfigTypeDef dma_cfg = {0};
    dma_cfg.Address = (uint32_t)&pdm_dma_buf[0];
    dma_cfg.DataLength = PDM_DMA_WORDS * 4u;
    dma_cfg.MsbOnly = DISABLE;
    pdm_half_ready = false;
    pdm_full_ready = false;
    pdm_overruns = 0;
    return HAL_MDF_AcqStart_DMA(&pdm_adf, &pdm_filter, &dma_cfg) == HAL_OK;
}

void pdm_adf_stop_dma(void)
{
    (void)HAL_MDF_AcqStop_DMA(&pdm_adf);
    HAL_NVIC_DisableIRQ(LPDMA1_Channel0_IRQn);
}

/* ADF digital-chain scaling, derived analytically:
 *  - 1-bit PDM input, SINC4 CIC at decimation 64: maximum DC gain is
 *    64^4 = 2^24, so the filter output is a signed ~25-bit value.
 *  - The reshape stage (RSF, decimation 4) is documented by ST as keeping
 *    output within 24 bits; right-aligned in the 32-bit FIFO word per
 *    DMA_DATA_RIGHTALIGN_ZEROPADDED.
 *  - Shifting right by 9 therefore maps the full-scale digital range onto
 *    16-bit PCM with essentially no clipping headroom loss (25 - 9 = 16).
 *  The previous interim >>8 under-used one bit and risked clipping at
 *  full scale; >>9 is the analytic best. The residual uncertainty is the
 *  exact composite RSF gain, bounded to a few dB, plus microphone unit
 *  spread (+-1 dB): the mandatory first-article test is a 94 dB SPL /
 *  1 kHz calibrator tone, which must read near 94 - 120 = -26 dBFS for
 *  the SPH0641LU4H-1's datasheet sensitivity of -26 dBFS/Pa (0 dBFS PCM16
 *  then corresponds to 120 dB SPL peak). Until that measurement lands,
 *  SPL figures derived from these files carry that documented tolerance. */
static int16_t pdm_to_pcm16(int32_t v)
{
    int32_t s = v >> 9;
    if (s > 32767) { return 32767; }
    if (s < -32768) { return -32768; }
    return (int16_t)s;
}

uint32_t pdm_adf_consume(int16_t *out, uint32_t max, uint32_t *overruns)
{
    if (!out || !max) { return 0; }
    if (overruns) {
        *overruns = pdm_overruns;
        pdm_overruns = 0;
    }
    const int32_t *src = 0;
    uint32_t count = 0;
    if (pdm_half_ready) {
        src = &pdm_dma_buf[0];
        count = PDM_DMA_HALF_SAMPLES;
    } else if (pdm_full_ready) {
        src = &pdm_dma_buf[PDM_DMA_HALF_SAMPLES];
        count = PDM_DMA_HALF_SAMPLES;
    } else {
        return 0;
    }
    if (count > max) { count = max; }
    for (uint32_t i = 0; i < count; i++) {
        out[i] = pdm_to_pcm16(src[i]);
    }
    /* Clear the flag only after the copy: the DMA does not touch a half
     * again until it wraps the other one, so no lock is needed. */
    if (src == &pdm_dma_buf[0]) {
        pdm_half_ready = false;
    } else {
        pdm_full_ready = false;
    }
    return count;
}


#else

bool pdm_adf_init(void) { return false; }
bool pdm_adf_start(void) { return false; }
bool pdm_adf_read(int32_t *s, uint32_t t) { (void)s; (void)t; return false; }
void pdm_adf_stop(void) {}
bool pdm_adf_start_dma(void) { return false; }
void pdm_adf_stop_dma(void) {}
uint32_t pdm_adf_consume(int16_t *o, uint32_t m, uint32_t *ov)
{
    (void)o; (void)m;
    if (ov) { *ov = 0; }
    return 0;
}

#endif
