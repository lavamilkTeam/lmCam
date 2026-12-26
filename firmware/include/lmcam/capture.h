#pragma once

#include <stdbool.h>
#include <stdint.h>

typedef enum { CAPTURE_PENDING, CAPTURE_DONE, CAPTURE_ERROR } capture_status_t;

bool capture_init(void);
bool capture_start(uint8_t *destination);
capture_status_t capture_status(void);
void capture_stop(void);
