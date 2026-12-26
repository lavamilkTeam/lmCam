// Exercise the production descriptors and UVC stack on a host with a fake DCD.
#include "tusb_config.h"
#undef CFG_TUSB_MCU
#define CFG_TUSB_MCU OPT_MCU_NONE
#define TUP_DCD_ENDPOINT_MAX 9
