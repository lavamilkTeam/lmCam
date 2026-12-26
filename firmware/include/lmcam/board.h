#pragma once

#include <stdbool.h>
#include <stdint.h>

bool board_init(void);
uint32_t board_millis(void);
bool board_host_present(void);
