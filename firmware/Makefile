DEPS ?= .deps
PREFIX ?= arm-none-eabi-
CC := $(PREFIX)gcc
CPU := -mcpu=cortex-m7 -mthumb -mfpu=fpv5-d16 -mfloat-abi=hard
BUILD := build
IMAGE := $(BUILD)/lmcam
TEST_IMAGE := $(BUILD)/lmcam-usb-test
DWC2 := portable/synopsys/dwc2
TUSB_VIDEO := $(DEPS)/tinyusb/src/class/video
CPPFLAGS := -DSTM32H743xx -DUSE_HAL_DRIVER -DHSE_VALUE=12000000U -DUSE_PWR_LDO_SUPPLY -Iinclude -Iconfig -I$(DEPS)/device/Include \
            -I$(DEPS)/cmsis/CMSIS/Core/Include -I$(DEPS)/hal/Inc -I$(DEPS)/ov \
            -I$(DEPS)/tinyusb/src $(EXTRA_CPPFLAGS)
CFLAGS := $(CPU) -std=gnu11 -Os -g3 -Wall -Wextra -ffunction-sections -fdata-sections -MMD -MP
LDFLAGS := $(CPU) -Tstm32h743zi.ld -nostartfiles -Wl,--gc-sections $(EXTRA_LDFLAGS)
HAL := stm32h7xx_hal $(addprefix stm32h7xx_hal_,cortex rcc rcc_ex gpio pwr pwr_ex dma dma_ex dcmi i2c i2c_ex)
USB := tusb tusb_fifo usbd usbd_control video_device dcd_dwc2 dwc2_common
APP := main board capture stream usb_video
OBJECTS := $(addprefix $(BUILD)/,$(addsuffix .o,$(APP) $(HAL) $(USB) ov5640 ov5640_reg system_stm32h7xx startup_stm32h743xx))
TEST_OBJECTS := $(filter-out $(addprefix $(BUILD)/,capture.o usb_video.o ov5640.o ov5640_reg.o),$(OBJECTS)) \
                $(BUILD)/usb_pattern.o $(BUILD)/usb_test_video.o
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

# Patch only the generated build input. Keep the pinned checkout unchanged.
$(BUILD)/video_device.c: $(TUSB_VIDEO)/video_device.c config/tinyusb-vs-alt0.patch | $(BUILD)
	patch --batch --fuzz=0 --reject-file=- -o $@.tmp $< < config/tinyusb-vs-alt0.patch
	mv $@.tmp $@

$(BUILD)/video_device.o: $(BUILD)/video_device.c Makefile
	$(CC) $(CPPFLAGS) -I$(TUSB_VIDEO) $(CFLAGS) -c $< -o $@

$(BUILD)/usb_pattern.o: tests/usb_pattern.c Makefile | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -Werror -c $< -o $@

$(BUILD)/usb_test_video.o: src/usb_video.c Makefile | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -Werror -DLMCAM_USB_PATTERN -c $< -o $@

$(IMAGE).elf: $(OBJECTS)
$(TEST_IMAGE).elf: $(TEST_OBJECTS)
$(IMAGE).elf $(TEST_IMAGE).elf: stm32h743zi.ld
	$(CC) $(LDFLAGS) -Wl,-Map=$(@:.elf=.map) $(filter %.o,$^) -Wl,--start-group -lc -lm -lgcc -lnosys -Wl,--end-group -o $@

$(BUILD)/%.bin: $(BUILD)/%.elf
	$(PREFIX)objcopy -O binary $< $@

test: | $(BUILD)
	$(HOSTCC) -std=c11 -Wall -Wextra -Werror -Iinclude tests/stream_test.c src/stream.c -o $(BUILD)/stream_test
	$(BUILD)/stream_test
	$(HOSTCC) -std=c11 -Wall -Wextra -Werror -Iinclude tests/pattern_test.c tests/usb_pattern.c -o $(BUILD)/pattern_test
	$(BUILD)/pattern_test

HOSTCC ?= cc
clean:
	rm -rf $(BUILD)

-include $(sort $(OBJECTS:.o=.d) $(TEST_OBJECTS:.o=.d))

.PHONY: check-image usb-test
check-image: $(IMAGE).bin
	python3 tests/check_image.py $(PREFIX)nm $(IMAGE)

usb-test: $(TEST_IMAGE).bin
	$(PREFIX)size $(TEST_IMAGE).elf
	python3 tests/check_image.py $(PREFIX)nm $(TEST_IMAGE) --pattern

TUSB_HOST_SRCS := $(addprefix $(DEPS)/tinyusb/src/,tusb.c common/tusb_fifo.c device/usbd.c \
                  device/usbd_control.c) $(BUILD)/video_device.c
.PHONY: test-usb
test-usb: $(BUILD)/video_device.c
	$(HOSTCC) -std=gnu11 -Wall -Wextra -Werror -Iinclude -Iconfig -Itests -I$(DEPS)/tinyusb/src -I$(TUSB_VIDEO) \
	    -DCFG_TUSB_CONFIG_FILE='"usb_host_config.h"' -DLMCAM_USB_PATTERN \
	    tests/usb_session_test.c tests/usb_pattern.c src/usb_video.c $(TUSB_HOST_SRCS) -o $(BUILD)/usb_session_test
	$(BUILD)/usb_session_test
