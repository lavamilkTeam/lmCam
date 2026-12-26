#pragma once

#include <stdint.h>

/* Call repeatedly on the same foreground thread as the USB device task. */
void stream_poll(uint32_t now_ms);
