/* SPDX-License-Identifier: AGPL-3.0-or-later */
/*
 * EcoCell v3 STM32U575 HAL module selection.
 * Enables only what the v1 recorder image initializes today; peripheral
 * modules (ADF/MDF, SDMMC, SD, UART, ADC, RTC, PCD) are added as their
 * drivers land — this file is the checklist.
 */
#ifndef STM32U5xx_HAL_CONF_H
#define STM32U5xx_HAL_CONF_H

#ifdef __cplusplus
extern "C" {
#endif

#define HAL_MODULE_ENABLED
#define HAL_ADC_MODULE_ENABLED
#define HAL_CORTEX_MODULE_ENABLED
#define HAL_DMA_MODULE_ENABLED
#define HAL_EXTI_MODULE_ENABLED
#define HAL_FLASH_MODULE_ENABLED
#define HAL_GPIO_MODULE_ENABLED
#define HAL_I2C_MODULE_ENABLED
#define HAL_ICACHE_MODULE_ENABLED
#define HAL_TIM_MODULE_ENABLED
#define HAL_MDF_MODULE_ENABLED
#define HAL_PWR_MODULE_ENABLED
#define HAL_RCC_MODULE_ENABLED
#define HAL_SD_MODULE_ENABLED
#define HAL_UART_MODULE_ENABLED

#define HSE_VALUE            16000000UL
#define HSE_STARTUP_TIMEOUT  100UL
#define MSI_VALUE            4000000UL
#define HSI_VALUE            16000000UL
#define HSI48_VALUE          48000000UL
#define LSI_VALUE            32000UL
#define LSI_STARTUP_TIMEOUT  130UL
#define LSE_VALUE            32768UL
#define LSE_STARTUP_TIMEOUT  5000UL
#define EXTERNAL_SAI1_CLOCK_VALUE 48000UL
#define EXTERNAL_SAI2_CLOCK_VALUE 48000UL

#define VDD_VALUE            3300UL
#define TICK_INT_PRIORITY    ((1UL << __NVIC_PRIO_BITS) - 1UL)
#define USE_RTOS             0U
#define USE_SD_TRANSCEIVER   0U
#define USE_SPI_CRC          0U

#define USE_HAL_ADC_REGISTER_CALLBACKS         0U
#define USE_HAL_CORTEX_REGISTER_CALLBACKS      0U
#define USE_HAL_EXTI_REGISTER_CALLBACKS        0U
#define USE_HAL_FLASH_REGISTER_CALLBACKS       0U
#define USE_HAL_GPIO_REGISTER_CALLBACKS        0U
#define USE_HAL_ICACHE_REGISTER_CALLBACKS      0U
#define USE_HAL_MDF_REGISTER_CALLBACKS         0U
#define USE_HAL_PWR_REGISTER_CALLBACKS         0U
#define USE_HAL_RCC_REGISTER_CALLBACKS         0U
#define USE_HAL_SD_REGISTER_CALLBACKS          0U
#define USE_HAL_UART_REGISTER_CALLBACKS        0U

#ifdef HAL_RCC_MODULE_ENABLED
#include "stm32u5xx_hal_rcc.h"
#endif
#ifdef HAL_GPIO_MODULE_ENABLED
#include "stm32u5xx_hal_gpio.h"
#endif
#ifdef HAL_CORTEX_MODULE_ENABLED
#include "stm32u5xx_hal_cortex.h"
#endif
#ifdef HAL_DMA_MODULE_ENABLED
#include "stm32u5xx_hal_dma.h"
#endif
#ifdef HAL_EXTI_MODULE_ENABLED
#include "stm32u5xx_hal_exti.h"
#endif
#ifdef HAL_FLASH_MODULE_ENABLED
#include "stm32u5xx_hal_flash.h"
#endif
#ifdef HAL_I2C_MODULE_ENABLED
#include "stm32u5xx_hal_i2c.h"
#endif
#ifdef HAL_ICACHE_MODULE_ENABLED
#include "stm32u5xx_hal_icache.h"
#endif
#ifdef HAL_PWR_MODULE_ENABLED
#include "stm32u5xx_hal_pwr.h"
#endif
#ifdef HAL_ADC_MODULE_ENABLED
#include "stm32u5xx_hal_adc.h"
#endif
#ifdef HAL_MDF_MODULE_ENABLED
#include "stm32u5xx_hal_mdf.h"
#endif
#ifdef HAL_TIM_MODULE_ENABLED
#include "stm32u5xx_hal_tim.h"
#endif
#ifdef HAL_SD_MODULE_ENABLED
#include "stm32u5xx_hal_sd.h"
#endif
#ifdef HAL_UART_MODULE_ENABLED
#include "stm32u5xx_hal_uart.h"
#endif

#ifdef USE_FULL_ASSERT
#define assert_param(expr) ((expr) ? (void)0U : assert_failed((uint8_t *)__FILE__, __LINE__))
void assert_failed(uint8_t *file, uint32_t line);
#else
#define assert_param(expr) ((void)0U)
#endif

#ifdef __cplusplus
}
#endif

#endif /* STM32U5xx_HAL_CONF_H */
