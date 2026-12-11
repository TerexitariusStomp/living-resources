// SPDX-License-Identifier: AGPL-3.0-or-later
#include "pps_capture.h"

#if defined(STM32U575xx)

#include "stm32u5xx_hal.h"

#define PPS_TIMER_HZ 1000000u   /* 1 MHz free-running capture clock */

static TIM_HandleTypeDef pps_tim;
static volatile uint32_t last_capture;
static volatile bool capture_pending;
static bool capture_active;

void TIM2_IRQHandler(void)
{
    if (__HAL_TIM_GET_FLAG(&pps_tim, TIM_FLAG_CC1)) {
        last_capture = pps_tim.Instance->CCR1;
        capture_pending = true;
        __HAL_TIM_CLEAR_FLAG(&pps_tim, TIM_FLAG_CC1);
    }
}

bool pps_capture_init(void)
{
    __HAL_RCC_TIM2_CLK_ENABLE();
    __HAL_RCC_GPIOA_CLK_ENABLE();

    GPIO_InitTypeDef g = {0};
    g.Pin = GPIO_PIN_0;
    g.Mode = GPIO_MODE_AF_PP;
    g.Pull = GPIO_NOPULL;
    g.Alternate = GPIO_AF1_TIM2;
    HAL_GPIO_Init(GPIOA, &g);

    /* Timer clock on APB1: when the APB prescaler is 1 the timer clock is
     * PCLK; otherwise it doubles. Compute the prescaler from the real tree
     * rather than assuming — the clock-tree work must not silently change
     * capture units. */
    uint32_t timclk = HAL_RCC_GetPCLK1Freq();
    /* APB1 timer clock doubles whenever the prescaler divides
     * (encoding 0b1xx in PPRE1[2:0]); 0b0xx means undivided. */
    if (((RCC->CFGR2 & RCC_CFGR2_PPRE1) >> RCC_CFGR2_PPRE1_Pos) >= 4u) {
        timclk *= 2u;
    }
    uint32_t prescaler = (timclk + PPS_TIMER_HZ - 1u) / PPS_TIMER_HZ;
    if (!prescaler) { prescaler = 1; }

    pps_tim.Instance = TIM2;
    pps_tim.Init.Prescaler = prescaler - 1u;
    pps_tim.Init.CounterMode = TIM_COUNTERMODE_UP;
    pps_tim.Init.Period = 0xFFFFFFFFu;
    pps_tim.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
    pps_tim.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    if (HAL_TIM_IC_Init(&pps_tim) != HAL_OK) { return false; }

    TIM_IC_InitTypeDef ic = {0};
    ic.ICPolarity = TIM_INPUTCHANNELPOLARITY_RISING;
    ic.ICSelection = TIM_ICSELECTION_DIRECTTI;
    ic.ICPrescaler = TIM_ICPSC_DIV1;
    ic.ICFilter = 0;
    if (HAL_TIM_IC_ConfigChannel(&pps_tim, &ic, TIM_CHANNEL_1) != HAL_OK) {
        return false;
    }
    HAL_NVIC_SetPriority(TIM2_IRQn, 1, 0);
    HAL_NVIC_EnableIRQ(TIM2_IRQn);
    if (HAL_TIM_IC_Start_IT(&pps_tim, TIM_CHANNEL_1) != HAL_OK) {
        return false;
    }
    capture_active = true;
    return true;
}

void pps_capture_service(pps_discipline_t *d, uint32_t rmc_epoch,
                         uint32_t rmc_age_ms)
{
    if (!d || !capture_active || !capture_pending) { return; }
    capture_pending = false;
    if (!rmc_epoch || rmc_age_ms >= 2000u) {
        return;   /* drop rather than mis-associate the integer second */
    }
    /* Association convention: receivers in the ATGM332D class emit the
     * RMC sentence shortly AFTER the top-of-second it describes, so the
     * capture pending when the sentence arrives is the pulse that opened
     * rmc_epoch itself — not rmc_epoch + 1. Receivers that output ahead
     * of the boundary invert this; the off-by-one risk is exactly why the
     * first-article procedure requires one oscilloscope comparison of
     * pulse edge vs RMC transmit timing. The constant is isolated here
     * precisely so that measurement can flip it without archaeology. */
    d->tick_hz = PPS_TIMER_HZ;
    pps_update(d, last_capture, rmc_epoch);
}

bool pps_capture_now(const pps_discipline_t *d, uint32_t *epoch_s,
                     uint16_t *epoch_ms)
{
    if (!capture_active || !d) { return false; }
    return pps_to_epoch(d, pps_tim.Instance->CNT, epoch_s, epoch_ms);
}

#else

bool pps_capture_init(void) { return false; }
void pps_capture_service(pps_discipline_t *d, uint32_t e, uint32_t a)
{
    (void)d; (void)e; (void)a;
}
bool pps_capture_now(const pps_discipline_t *d, uint32_t *s, uint16_t *m)
{
    (void)d; (void)s; (void)m;
    return false;
}

#endif
