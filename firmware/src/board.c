#include "lmcam/board.h"
#include "stm32h7xx_hal.h"
#include "device/dcd.h"

static bool clock_start(void)
{
    if (HAL_PWREx_ConfigSupply(PWR_LDO_SUPPLY) != HAL_OK) return false;
    __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE1);
    uint32_t start = HAL_GetTick();
    while (!__HAL_PWR_GET_FLAG(PWR_FLAG_VOSRDY)) {
        if (HAL_GetTick() - start > 100U) return false;
    }

    // HSE 12 MHz / 3 * 120 = 480 MHz, P = 240 MHz, Q = 48 MHz.
    RCC_OscInitTypeDef osc = {
        .OscillatorType = RCC_OSCILLATORTYPE_HSE, .HSEState = RCC_HSE_ON,
        .PLL = { .PLLState = RCC_PLL_ON, .PLLSource = RCC_PLLSOURCE_HSE,
                 .PLLM = 3, .PLLN = 120, .PLLP = 2, .PLLQ = 10, .PLLR = 4,
                 .PLLRGE = RCC_PLL1VCIRANGE_2, .PLLVCOSEL = RCC_PLL1VCOWIDE }
    };
    if (HAL_RCC_OscConfig(&osc) != HAL_OK) return false;
    RCC_ClkInitTypeDef clk = {
        .ClockType = RCC_CLOCKTYPE_SYSCLK | RCC_CLOCKTYPE_HCLK | RCC_CLOCKTYPE_PCLK1 |
                     RCC_CLOCKTYPE_PCLK2 | RCC_CLOCKTYPE_D1PCLK1 | RCC_CLOCKTYPE_D3PCLK1,
        .SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK, .SYSCLKDivider = RCC_SYSCLK_DIV1,
        .AHBCLKDivider = RCC_HCLK_DIV2, .APB1CLKDivider = RCC_APB1_DIV2,
        .APB2CLKDivider = RCC_APB2_DIV2, .APB3CLKDivider = RCC_APB3_DIV2,
        .APB4CLKDivider = RCC_APB4_DIV2
    };
    if (HAL_RCC_ClockConfig(&clk, FLASH_LATENCY_3) != HAL_OK) return false;
    RCC_PeriphCLKInitTypeDef peripheral = {
        .PeriphClockSelection = RCC_PERIPHCLK_USB | RCC_PERIPHCLK_I2C123,
        .UsbClockSelection = RCC_USBCLKSOURCE_PLL,
        .I2c123ClockSelection = RCC_I2C123CLKSOURCE_D2PCLK1
    };
    return HAL_RCCEx_PeriphCLKConfig(&peripheral) == HAL_OK &&
           HAL_RCC_GetHCLKFreq() == 120000000U && HAL_RCC_GetPCLK1Freq() == 60000000U;
}

bool board_init(void)
{
    // D-cache stays off so AXI SRAM is coherent with DCMI DMA.
    SCB_EnableICache();
    if (HAL_Init() != HAL_OK || !clock_start()) return false;
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_GPIOC_CLK_ENABLE();
    __HAL_RCC_GPIOD_CLK_ENABLE();
    __HAL_RCC_GPIOE_CLK_ENABLE();

    GPIO_InitTypeDef pin = { .Pin = GPIO_PIN_13, .Mode = GPIO_MODE_INPUT, .Pull = GPIO_NOPULL };
    HAL_GPIO_Init(GPIOB, &pin);
    // Keep ESP32 CS deasserted even in the no-radio build. No other SPI pins driven.
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_15, GPIO_PIN_SET);
    pin.Pin = GPIO_PIN_15;
    pin.Mode = GPIO_MODE_OUTPUT_PP;
    HAL_GPIO_Init(GPIOA, &pin);

    pin.Pin = GPIO_PIN_11 | GPIO_PIN_12;
    pin.Mode = GPIO_MODE_AF_PP;
    pin.Alternate = GPIO_AF10_OTG2_FS;
    pin.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
    HAL_GPIO_Init(GPIOA, &pin);
    HAL_PWREx_EnableUSBVoltageDetector();
    __HAL_RCC_USB2_OTG_FS_CLK_ENABLE();
    HAL_NVIC_SetPriority(OTG_FS_IRQn, 6, 0);
    return true;
}

void SysTick_Handler(void) { HAL_IncTick(); }
uint32_t board_millis(void) { return HAL_GetTick(); }

bool board_host_present(void)
{
    // Q1 pulls USB_DET_N low on VBUS. R10 pulls it to board VDD when unplugged.
    return HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_13) == GPIO_PIN_RESET;
}

// TinyUSB 0.20.0's DWC2 driver leaves this hook to the board. The weak
// fallback aborts deinit after disconnecting and disabling the IRQ.
bool dcd_deinit(uint8_t rhport)
{
    if (rhport != 0) return false;
    __HAL_RCC_USB2_OTG_FS_FORCE_RESET();
    __DSB();
    __HAL_RCC_USB2_OTG_FS_RELEASE_RESET();
    __DSB();
    NVIC_ClearPendingIRQ(OTG_FS_IRQn);
    return true;
}
