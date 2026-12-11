# SPDX-License-Identifier: AGPL-3.0-or-later
# EcoCell v3 STM32U575ZGTx recorder image.
# Needs the GNU Arm toolchain (arm-none-eabi-gcc) and an STM32CubeU5
# checkout; both default to the local ~/.local/opt install.

STM32CUBE_U5 ?= $(HOME)/.local/opt/STM32CubeU5
ARM_GCC_LOCAL := $(firstword $(wildcard \
  $(HOME)/.local/opt/arm-gnu-toolchain-*/bin/arm-none-eabi-gcc))
ARM_PREFIX   ?= $(if $(ARM_GCC_LOCAL),$(patsubst %gcc,%,$(ARM_GCC_LOCAL)),arm-none-eabi-)
CC      := $(ARM_PREFIX)gcc
OBJCOPY := $(ARM_PREFIX)objcopy
SIZE    := $(ARM_PREFIX)size

CUBE_DEV  := $(STM32CUBE_U5)/Drivers/CMSIS/Device/ST/STM32U5xx
CUBE_CMSIS:= $(STM32CUBE_U5)/Drivers/CMSIS/Include
CUBE_HAL  := $(STM32CUBE_U5)/Drivers/STM32U5xx_HAL_Driver

BUILD := build
TARGET := ecocell-u5

CFLAGS := -mcpu=cortex-m33 -mthumb -mfpu=fpv5-sp-d16 -mfloat-abi=hard \
  -DSTM32U575xx -DUSE_HAL_DRIVER \
  -Os -ffunction-sections -fdata-sections -Wall -Wextra \
  -Isrc -Iplatform -Ithird_party/fatfs/src \
  -I$(CUBE_DEV)/Include -I$(CUBE_CMSIS) \
  -I$(CUBE_HAL)/Inc -I../common/c

CSRCS := src/main.c \
  src/power_sense.c \
  src/uartx.c \
  src/rak_uart.c \
  src/rak_session.c \
  src/lorawan_session.c \
  src/gnss_lpuart.c \
  src/env_i2c.c \
  src/s3_link.c \
  src/dbg_uart.c \
  src/syscalls.c \
  src/pdm_adf.c \
  src/sd_spool.c \
  src/guano.c \
  src/audio_policy.c \
  src/sched_core.c \
  src/pps_core.c \
  src/pps_capture.c \
  src/rtc_rx8900.c \
  src/wav.c \
  src/audio_spool.c \
  src/sd_capacity.c \
  src/img_spool.c \
  third_party/fatfs/src/ff.c \
  ../common/c/v3_power.c \
  ../common/c/v3_regulatory.c \
  ../common/c/v3_frame.c \
  ../common/c/v3_telemetry.c \
  ../common/c/v3_telemetry2.c \
  ../common/c/v3_chunk.c \
  ../common/c/v3_spool.c \
  $(CUBE_DEV)/Source/Templates/system_stm32u5xx.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_cortex.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_rcc.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_rcc_ex.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_gpio.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_pwr.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_pwr_ex.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_flash.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_flash_ex.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_icache.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_exti.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_adc.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_adc_ex.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_uart.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_uart_ex.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_i2c.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_i2c_ex.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_mdf.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_sd.c \
  $(CUBE_HAL)/Src/stm32u5xx_ll_sdmmc.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_sd_ex.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_dma.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_dma_ex.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_tim.c \
  $(CUBE_HAL)/Src/stm32u5xx_hal_tim_ex.c

ASRCS := $(CUBE_DEV)/Source/Templates/gcc/startup_stm32u575xx.s

OBJS := $(addprefix $(BUILD)/,$(notdir $(CSRCS:.c=.o))) \
        $(BUILD)/startup_stm32u575xx.o

LDFLAGS := -mcpu=cortex-m33 -mthumb -mfpu=fpv5-sp-d16 -mfloat-abi=hard \
  -Tplatform/STM32U575ZGTx_FLASH.ld \
  -Wl,--gc-sections -Wl,-Map=$(BUILD)/$(TARGET).map --specs=nano.specs \
  --specs=nosys.specs

vpath %.c src ../common/c third_party/fatfs/src \
  $(CUBE_DEV)/Source/Templates $(CUBE_HAL)/Src

all: $(BUILD)/$(TARGET).elf $(BUILD)/$(TARGET).bin $(BUILD)/$(TARGET).hex
	$(SIZE) $(BUILD)/$(TARGET).elf

$(BUILD):
	mkdir -p $(BUILD)

$(BUILD)/%.o: %.c | $(BUILD)
	$(CC) $(CFLAGS) -c $< -o $@

$(BUILD)/startup_stm32u575xx.o: $(ASRCS) | $(BUILD)
	$(CC) $(CFLAGS) -c $< -o $@

$(BUILD)/$(TARGET).elf: $(OBJS)
	$(CC) $(OBJS) $(LDFLAGS) -o $@

$(BUILD)/$(TARGET).bin: $(BUILD)/$(TARGET).elf
	$(OBJCOPY) -O binary $< $@

$(BUILD)/$(TARGET).hex: $(BUILD)/$(TARGET).elf
	$(OBJCOPY) -O ihex $< $@

clean:
	rm -rf $(BUILD)

.PHONY: all clean
