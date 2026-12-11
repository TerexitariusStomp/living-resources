// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * FAT32 telemetry spool on SDMMC1. Mount only; never format or repair media.
 * Each stored record is CRC-protected and synced before any UART forwarding.
 */

#include "sd_spool.h"

#if defined(STM32U575xx)

#include "diskio.h"
#include "ff.h"
#include "stm32u5xx_hal.h"
#include "v3_spool.h"

#define SD_SECTOR_SIZE 512u
#define SD_LOG_PATH "0:/ECV3LOG.BIN"

static SD_HandleTypeDef u5_sd;
static HAL_SD_CardInfoTypeDef card_info;
static FATFS sd_fs;

FATFS *sd_spool_fs(void)
{
    return &sd_fs;
}
static bool card_ready;
static bool volume_mounted;
static bool media_removed_latched;

static bool card_detected(void)
{
    return HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_8) == GPIO_PIN_RESET;
}

static bool media_available(void)
{
    if (media_removed_latched) { return false; }
    if (!card_detected()) {
        if (card_ready) {
            card_ready = false;
            volume_mounted = false;
            media_removed_latched = true;
        }
        return false;
    }
    return true;
}

static bool card_transfer_ready(void)
{
    uint32_t start = HAL_GetTick();
    while (HAL_SD_GetCardState(&u5_sd) != HAL_SD_CARD_TRANSFER) {
        if ((uint32_t)(HAL_GetTick() - start) >= 2000u) { return false; }
    }
    return true;
}

static bool create_or_validate_log(void)
{
    FIL file;
    uint8_t header[V3_SPOOL_FILE_HEADER_SIZE];
    UINT transferred = 0;
    FRESULT result = f_open(&file, SD_LOG_PATH, FA_READ);

    if (result == FR_NO_FILE) {
        result = f_open(&file, SD_LOG_PATH, FA_CREATE_NEW | FA_WRITE);
        if (result != FR_OK) { return false; }
        bool encoded = v3_spool_file_header_encode(header);
        bool written = encoded &&
                       f_write(&file, header, sizeof(header), &transferred) == FR_OK &&
                       transferred == sizeof(header) &&
                       f_sync(&file) == FR_OK;
        FRESULT closed = f_close(&file);
        return written && closed == FR_OK;
    }
    if (result != FR_OK) { return false; }

    bool valid = f_read(&file, header, sizeof(header), &transferred) == FR_OK &&
                 transferred == sizeof(header) &&
                 v3_spool_file_header_valid(header, sizeof(header));
    result = f_close(&file);
    return valid && result == FR_OK;
}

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
    g.Pull = GPIO_PULLUP;
    g.Alternate = 0;
    g.Pin = GPIO_PIN_8;
    HAL_GPIO_Init(GPIOA, &g);
    card_ready = false;
    volume_mounted = false;
    media_removed_latched = false;
    if (!card_detected()) { return false; }

    u5_sd.Instance = SDMMC1;
    u5_sd.Init.ClockEdge = SDMMC_CLOCK_EDGE_RISING;
    u5_sd.Init.ClockPowerSave = SDMMC_CLOCK_POWER_SAVE_DISABLE;
    u5_sd.Init.BusWide = SDMMC_BUS_WIDE_1B;
    u5_sd.Init.HardwareFlowControl = SDMMC_HARDWARE_FLOW_CONTROL_DISABLE;
    u5_sd.Init.ClockDiv = 2;
    if (HAL_SD_Init(&u5_sd) != HAL_OK ||
        HAL_SD_ConfigWideBusOperation(&u5_sd, SDMMC_BUS_WIDE_4B) != HAL_OK ||
        HAL_SD_GetCardInfo(&u5_sd, &card_info) != HAL_OK ||
        card_info.LogBlockSize != SD_SECTOR_SIZE) {
        return false;
    }
    card_ready = true;

    /* No f_mkfs path exists: an absent or non-FAT card is never reformatted. */
    if (f_mount(&sd_fs, "0:", 1) != FR_OK) {
        (void)f_mount(NULL, "0:", 0);
        card_ready = false;
        return false;
    }
    volume_mounted = true;
    if (!create_or_validate_log()) {
        (void)f_mount(NULL, "0:", 0);
        volume_mounted = false;
        card_ready = false;
        return false;
    }
    return true;
}

bool sd_spool_present(void)
{
    return card_ready && media_available();
}

int sd_spool_append(uint8_t kind, const uint8_t *payload, uint16_t length)
{
    if (!volume_mounted || !sd_spool_present()) { return -1; }
    uint8_t record[V3_SPOOL_MAX_RECORD];
    size_t record_length = 0;
    if (!v3_spool_record_encode(kind, payload, length, record,
                                sizeof(record), &record_length)) {
        return -1;
    }

    FIL file;
    if (f_open(&file, SD_LOG_PATH, FA_OPEN_APPEND | FA_WRITE) != FR_OK) {
        return -1;
    }
    UINT transferred = 0;
    FRESULT result = f_write(&file, record, (UINT)record_length, &transferred);
    if (result == FR_OK && transferred == record_length) {
        result = f_sync(&file);
    } else if (result == FR_OK) {
        result = FR_DISK_ERR;
    }
    FRESULT close_result = f_close(&file);
    return result == FR_OK && close_result == FR_OK
           ? (int)record_length : -1;
}

DSTATUS disk_initialize(BYTE pdrv)
{
    if (pdrv != 0) { return STA_NOINIT; }
    if (!media_available()) { return STA_NOINIT | STA_NODISK; }
    return card_ready ? 0 : STA_NOINIT;
}

DSTATUS disk_status(BYTE pdrv)
{
    return disk_initialize(pdrv);
}

DRESULT disk_read(BYTE pdrv, BYTE *buffer, LBA_t sector, UINT count)
{
    if (pdrv != 0 || !buffer || !count) { return RES_PARERR; }
    if (!card_ready || !media_available()) { return RES_NOTRDY; }
    if (HAL_SD_ReadBlocks(&u5_sd, buffer, (uint32_t)sector, count, 2000) !=
        HAL_OK) {
        return RES_ERROR;
    }
    return RES_OK;
}

DRESULT disk_write(BYTE pdrv, const BYTE *buffer, LBA_t sector, UINT count)
{
    if (pdrv != 0 || !buffer || !count) { return RES_PARERR; }
    if (!card_ready || !media_available()) { return RES_NOTRDY; }
    if (HAL_SD_WriteBlocks(&u5_sd, buffer, (uint32_t)sector, count, 2000) !=
        HAL_OK) {
        return RES_ERROR;
    }
    return RES_OK;
}

DRESULT disk_ioctl(BYTE pdrv, BYTE command, void *buffer)
{
    if (pdrv != 0) { return RES_PARERR; }
    if (!card_ready || !media_available()) { return RES_NOTRDY; }
    if (command == CTRL_SYNC) {
        return card_transfer_ready() ? RES_OK : RES_ERROR;
    }
    if (!buffer) { return RES_PARERR; }
    if (command == GET_SECTOR_COUNT) {
        *(DWORD *)buffer = card_info.LogBlockNbr;
        return RES_OK;
    }
    if (command == GET_SECTOR_SIZE) {
        *(WORD *)buffer = SD_SECTOR_SIZE;
        return RES_OK;
    }
    if (command == GET_BLOCK_SIZE) {
        *(DWORD *)buffer = 1;
        return RES_OK;
    }
    return RES_PARERR;
}

#else

bool sd_spool_init(void) { return false; }
bool sd_spool_present(void) { return false; }
int sd_spool_append(uint8_t k, const uint8_t *p, uint16_t n)
        { (void)k; (void)p; (void)n; return -1; }

#endif
