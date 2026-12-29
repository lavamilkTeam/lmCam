#include "lmcam/capture.h"
#include "lmcam/video.h"

#include "stm32h7xx_hal.h"
#include "ov5640.h"

// U4 sits below the lens when viewed from the camera side of the board.
// Set to 0 for a module which already compensates for the mounting orientation.
#ifndef LMCAM_ROTATE_180
#define LMCAM_ROTATE_180 1
#endif

static DCMI_HandleTypeDef dcmi;
static DMA_HandleTypeDef dma;
static I2C_HandleTypeDef i2c;
static OV5640_Object_t sensor;
static volatile capture_status_t status;

_Static_assert(VIDEO_FRAME_BYTES % 4 == 0 && VIDEO_FRAME_BYTES / 4 <= 65535,
               "DCMI snapshot needs one DMA transfer");
_Static_assert(VIDEO_WIDTH == 320 && VIDEO_HEIGHT == 240, "Review the OV5640 mode");

static void camera_pins(void)
{
    // Hold the sensor in reset and power-down until SCCB is ready.
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0, GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_5, GPIO_PIN_SET);
    GPIO_InitTypeDef pin = { .Mode = GPIO_MODE_OUTPUT_PP, .Pin = GPIO_PIN_0 };
    HAL_GPIO_Init(GPIOB, &pin);
    pin.Pin = GPIO_PIN_5;
    HAL_GPIO_Init(GPIOD, &pin);

    // CN1 and U4 share PB8/PB9. Only R8/R9 should pull them up to TP_3V0.
    pin.Mode = GPIO_MODE_AF_OD;
    pin.Pull = GPIO_NOPULL;
    pin.Alternate = GPIO_AF4_I2C1;
    pin.Speed = GPIO_SPEED_FREQ_MEDIUM;
    pin.Pin = GPIO_PIN_8 | GPIO_PIN_9;
    HAL_GPIO_Init(GPIOB, &pin);

    pin.Mode = GPIO_MODE_AF_PP;
    pin.Alternate = GPIO_AF13_DCMI;
    pin.Speed = GPIO_SPEED_FREQ_HIGH;
    pin.Pin = GPIO_PIN_4 | GPIO_PIN_6;
    HAL_GPIO_Init(GPIOA, &pin);
    pin.Pin = GPIO_PIN_6 | GPIO_PIN_7;
    HAL_GPIO_Init(GPIOB, &pin);
    pin.Pin = GPIO_PIN_6 | GPIO_PIN_7 | GPIO_PIN_8 | GPIO_PIN_9;
    HAL_GPIO_Init(GPIOC, &pin);
    pin.Pin = GPIO_PIN_4 | GPIO_PIN_5 | GPIO_PIN_6;
    HAL_GPIO_Init(GPIOE, &pin);
}

static int32_t bus_ready(void) { return 0; }
static int32_t tick_ms(void) { return (int32_t)HAL_GetTick(); }

static int32_t write_reg(uint16_t addr, uint16_t reg, uint8_t *buf, uint16_t len)
{
    return HAL_I2C_Mem_Write(&i2c, addr, reg, I2C_MEMADD_SIZE_16BIT, buf, len, 30) == HAL_OK ? 0 : -1;
}

static int32_t read_reg(uint16_t addr, uint16_t reg, uint8_t *buf, uint16_t len)
{
    return HAL_I2C_Mem_Read(&i2c, addr, reg, I2C_MEMADD_SIZE_16BIT, buf, len, 30) == HAL_OK ? 0 : -1;
}

static bool sensor_init(void)
{
    __HAL_RCC_I2C1_CLK_ENABLE();
    i2c.Instance = I2C1;
    // PCLK1 60 MHz, 100 ns prescaled tick, standard mode with board pull-ups.
    i2c.Init.Timing = 0x50322F32U;
    i2c.Init.AddressingMode = I2C_ADDRESSINGMODE_7BIT;
    if (HAL_I2C_Init(&i2c) != HAL_OK) return false;
    HAL_Delay(5);
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_5, GPIO_PIN_RESET);
    HAL_Delay(5);
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0, GPIO_PIN_SET);
    HAL_Delay(30);

    // U4 has no XCLK. This requires the module's oscillator.
    OV5640_IO_t io = { .Init = bus_ready, .DeInit = bus_ready, .Address = 0x3CU << 1,
                       .WriteReg = write_reg, .ReadReg = read_reg, .GetTick = tick_ms };
    sensor.Mode = PARALLEL_MODE;
    uint32_t chip = 0;
    if (OV5640_RegisterBusIO(&sensor, &io) != OV5640_OK ||
        OV5640_ReadID(&sensor, &chip) != OV5640_OK || chip != 0x5640) return false;
    if (OV5640_Init(&sensor, OV5640_R320x240, OV5640_YUV422) != OV5640_OK) return false;
    // The pinned OV5640 parallel-mode table starts flipped (3820/21 = 06/00).
    // Reverse BOTH axes relative to that state, preserving timing and binning.
    const uint32_t view = LMCAM_ROTATE_180 ? OV5640_MIRROR : OV5640_FLIP;
    if (OV5640_MirrorFlipConfig(&sensor, view) != OV5640_OK) return false;
    uint32_t pclk, href, vsync;
    uint8_t format = 0;
    return OV5640_GetPolarities(&sensor, &pclk, &href, &vsync) == OV5640_OK &&
           pclk == OV5640_POLARITY_PCLK_HIGH && href == OV5640_POLARITY_HREF_HIGH &&
           vsync == OV5640_POLARITY_VSYNC_HIGH &&
           read_reg(io.Address, OV5640_FORMAT_CTRL00, &format, 1) == 0 && format == 0x30;
}

bool capture_init(void)
{
    camera_pins();
    if (!sensor_init()) return false;
    __HAL_RCC_DMA2_CLK_ENABLE();
    __HAL_RCC_DCMI_CLK_ENABLE();
    dma.Instance = DMA2_Stream1;
    dma.Init.Request = DMA_REQUEST_DCMI;
    dma.Init.Direction = DMA_PERIPH_TO_MEMORY;
    dma.Init.PeriphInc = DMA_PINC_DISABLE;
    dma.Init.MemInc = DMA_MINC_ENABLE;
    dma.Init.PeriphDataAlignment = DMA_PDATAALIGN_WORD;
    dma.Init.MemDataAlignment = DMA_MDATAALIGN_WORD;
    dma.Init.Mode = DMA_NORMAL;
    dma.Init.Priority = DMA_PRIORITY_VERY_HIGH;
    dma.Init.FIFOMode = DMA_FIFOMODE_ENABLE;
    dma.Init.FIFOThreshold = DMA_FIFO_THRESHOLD_FULL;
    dma.Init.MemBurst = DMA_MBURST_INC4;
    dma.Init.PeriphBurst = DMA_PBURST_SINGLE;
    if (HAL_DMA_Init(&dma) != HAL_OK) return false;
    __HAL_LINKDMA(&dcmi, DMA_Handle, dma);

    dcmi.Instance = DCMI;
    dcmi.Init.SynchroMode = DCMI_SYNCHRO_HARDWARE;
    dcmi.Init.PCKPolarity = DCMI_PCKPOLARITY_RISING;
    dcmi.Init.VSPolarity = DCMI_VSPOLARITY_HIGH;
    dcmi.Init.HSPolarity = DCMI_HSPOLARITY_HIGH;
    dcmi.Init.CaptureRate = DCMI_CR_ALL_FRAME;
    dcmi.Init.ExtendedDataMode = DCMI_EXTEND_DATA_8B;
    dcmi.Init.JPEGMode = DCMI_JPEG_DISABLE;
    dcmi.Init.ByteSelectMode = DCMI_BSM_ALL;
    dcmi.Init.LineSelectMode = DCMI_LSM_ALL;
    if (HAL_DCMI_Init(&dcmi) != HAL_OK) return false;
    HAL_NVIC_SetPriority(DMA2_Stream1_IRQn, 4, 0);
    HAL_NVIC_SetPriority(DCMI_IRQn, 5, 0);
    HAL_NVIC_EnableIRQ(DMA2_Stream1_IRQn);
    HAL_NVIC_EnableIRQ(DCMI_IRQn);
    return true;
}

bool capture_start(uint8_t *destination)
{
    status = CAPTURE_PENDING;
    __HAL_DCMI_CLEAR_FLAG(&dcmi, DCMI_FLAG_FRAMERI | DCMI_FLAG_OVRRI | DCMI_FLAG_ERRRI);
    __HAL_DCMI_ENABLE_IT(&dcmi, DCMI_IT_OVR | DCMI_IT_ERR);
    if (HAL_DCMI_Start_DMA(&dcmi, DCMI_MODE_SNAPSHOT, (uint32_t)destination,
                           VIDEO_FRAME_BYTES / sizeof(uint32_t)) == HAL_OK) return true;
    capture_stop();
    return false;
}

void capture_stop(void)
{
    HAL_DCMI_Stop(&dcmi);
    status = CAPTURE_ERROR;
}

capture_status_t capture_status(void) { return status; }
void DCMI_IRQHandler(void) { HAL_DCMI_IRQHandler(&dcmi); }
void DMA2_Stream1_IRQHandler(void) { HAL_DMA_IRQHandler(&dma); }

void HAL_DCMI_FrameEventCallback(DCMI_HandleTypeDef *handle)
{
    if (handle != &dcmi || status != CAPTURE_PENDING) return;
    __DMB();
    status = __HAL_DMA_GET_COUNTER(&dma) == 0 ? CAPTURE_DONE : CAPTURE_ERROR;
}

void HAL_DCMI_ErrorCallback(DCMI_HandleTypeDef *handle)
{
    if (handle == &dcmi) status = CAPTURE_ERROR;
}
