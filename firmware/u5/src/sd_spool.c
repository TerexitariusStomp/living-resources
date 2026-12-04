// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * SD spool on SDMMC1: PC8-PC11 D0-D3, PC12 CK, PD2 CMD (AF12), PA8 card
 * detect. v1 writes raw 512-byte blocks with a checkpointed head index —
 * a filesystem (FileX/LevelX or FatFs) can replace this once the SD
 * partitioning spec is frozen.
 */

#include "sd_spool.h"

#if defined(STM32U575xx)

#include "stm32u5xx_hal.h"

static SD_HandleTypeDef u5_sd;

bool sd_spool_init(void)
{
    __HAL_RCC_GPIOC_CLK_ENABLE();
    __HAL_RCC_GPIOD_CLK_ENABLE();
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_SDMMC1_CLK_ENABLE();

    GPIO_InitTypeDef g = {0};
    g.Mode = GPIO_MODE_AF_PP;
    g.Pull = GPIO_PULLUP;
    g.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
    g.Alternate = GPIO_AF12_SDMMC1;
    g.Pin = GPIO_PIN_8 | GPIO_PIN_9 | GPIO_PIN_10 | GPIO_PIN_11 | GPIO_PIN_12;
    HAL_GPIO_Init(GPIOC, &g);
    g.Pin = GPIO_PIN_2;
    HAL_GPIO_Init(GPIOD, &g);

    g.Mode = GPIO_MODE_INPUT;
    g.Alternate = 0;
    g.Pin = GPIO_PIN_8;                    /* SD_CD */
    HAL_GPIO_Init(GPIOA, &g);

    u5_sd.Instance = SDMMC1;
    u5_sd.Init.ClockEdge = SDMMC_CLOCK_EDGE_RISING;
    u5_sd.Init.ClockPowerSave = SDMMC_CLOCK_POWER_SAVE_DISABLE;
    u5_sd.Init.BusWide = SDMMC_BUS_WIDE_4B;
    u5_sd.Init.HardwareFlowControl = SDMMC_HARDWARE_FLOW_CONTROL_DISABLE;
    u5_sd.Init.ClockDiv = 2;
    return HAL_SD_Init(&u5_sd) == HAL_OK;
}

bool sd_spool_present(void)
{
    return HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_8) == GPIO_PIN_RESET;
}

int sd_spool_write(uint32_t block, const uint8_t *data, uint32_t blocks)
{
    if (!data || !blocks) { return -1; }
    return HAL_SD_WriteBlocks(&u5_sd, (uint8_t *)data, block, blocks,
                              2000) == HAL_OK ? (int)blocks : -1;
}

int sd_spool_read(uint32_t block, uint8_t *data, uint32_t blocks)
{
    if (!data || !blocks) { return -1; }
    return HAL_SD_ReadBlocks(&u5_sd, data, block, blocks,
                             2000) == HAL_OK ? (int)blocks : -1;
}

#else

bool sd_spool_init(void) { return false; }
bool sd_spool_present(void) { return false; }
int  sd_spool_write(uint32_t b, const uint8_t *d, uint32_t n)
        { (void)b; (void)d; (void)n; return -1; }
int  sd_spool_read(uint32_t b, uint8_t *d, uint32_t n)
        { (void)b; (void)d; (void)n; return -1; }

#endif
