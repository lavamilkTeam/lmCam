#pragma once

#include <stdbool.h>
#include <stdint.h>

enum {
    VIDEO_WIDTH = 320,
    VIDEO_HEIGHT = 240,
    VIDEO_FRAME_BYTES = VIDEO_WIDTH * VIDEO_HEIGHT * 2,
    VIDEO_FPS = 5,
    VIDEO_PERIOD_MS = 1000 / VIDEO_FPS,
};

void video_poll(bool vbus);
bool video_requested(void);
bool video_busy(void);
/* A successful transfer retains the frame until video_busy() becomes false. */
bool video_submit(uint8_t *frame);
