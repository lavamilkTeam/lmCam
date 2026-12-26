DEPS ?= .deps
PREFIX ?= arm-none-eabi-
CC := $(PREFIX)gcc
CPU := -mcpu=cortex-m7 -mthumb -mfpu=fpv5-d16 -mfloat-abi=hard
BUILD := build
IMAGE := $(BUILD)/lmcam
DWC2 := portable/synopsys/dwc2
CPPFLAGS := -DSTM32H743xx -DUSE_HAL_DRIVER -DHSE_VALUE=12000000U -DUSE_PWR_LDO_SUPPLY -Iinclude -Iconfig -I$(DEPS)/device/Include \
            -I$(DEPS)/cmsis/CMSIS/Core/Include -I$(DEPS)/hal/Inc -I$(DEPS)/ov \
            -I$(DEPS)/tinyusb/src $(EXTRA_CPPFLAGS)
CFLAGS := $(CPU) -std=gnu11 -Os -g3 -Wall -Wextra -ffunction-sections -fdata-sections -MMD -MP
LDFLAGS := $(CPU) -Tstm32h743zi.ld -nostartfiles -Wl,--gc-sections,-Map=$(IMAGE).map $(EXTRA_LDFLAGS)
HAL := stm32h7xx_hal $(addprefix stm32h7xx_hal_,cortex rcc rcc_ex gpio pwr pwr_ex dma dma_ex dcmi i2c i2c_ex)
USB := tusb tusb_fifo usbd usbd_control video_device dcd_dwc2 dwc2_common
APP := main board capture stream usb_video
OBJECTS := $(addprefix $(BUILD)/,$(addsuffix .o,$(APP) $(HAL) $(USB) ov5640 ov5640_reg system_stm32h7xx startup_stm32h743xx))
vpath %.c src $(DEPS)/hal/Src $(DEPS)/device/Source/Templates $(DEPS)/ov \
        $(addprefix $(DEPS)/tinyusb/src/,. common device class/video $(DWC2))
vpath %.s $(DEPS)/device/Source/Templates/gcc

.PHONY: all deps clean test
all: $(IMAGE).bin
	$(PREFIX)size $(IMAGE).elf

deps:
	DEPS="$(DEPS)" ./fetch-deps.sh

$(BUILD):
	mkdir -p $@

$(addprefix $(BUILD)/,$(addsuffix .o,$(APP))): CFLAGS += -Werror

$(BUILD)/%.o: %.c Makefile | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@

$(BUILD)/%.o: %.s Makefile | $(BUILD)
	$(CC) $(CPU) -c $< -o $@

$(IMAGE).elf: $(OBJECTS) stm32h743zi.ld
	$(CC) $(LDFLAGS) $(OBJECTS) -Wl,--start-group -lc -lm -lgcc -lnosys -Wl,--end-group -o $@

$(IMAGE).bin: $(IMAGE).elf
	$(PREFIX)objcopy -O binary $< $@

test: | $(BUILD)
	$(HOSTCC) -std=c11 -Wall -Wextra -Werror -Iinclude tests/stream_test.c src/stream.c -o $(BUILD)/stream_test
	$(BUILD)/stream_test

HOSTCC ?= cc
clean:
	rm -rf $(BUILD)

-include $(OBJECTS:.o=.d)

.PHONY: check-image
check-image: $(IMAGE).bin
	python3 tests/check_image.py $(PREFIX)nm $(IMAGE)
