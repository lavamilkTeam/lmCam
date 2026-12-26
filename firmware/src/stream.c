#include "lmcam/stream.h"
#include "lmcam/capture.h"
#include "lmcam/video.h"

#include <stdint.h>

enum { CAPTURE_TIMEOUT_MS = 500, RETRY_MS = 50 };
static uint8_t frames[2][VIDEO_FRAME_BYTES]
    __attribute__((section(".frames"), aligned(32)));
static enum { IDLE, FILLING, READY, RETRY } state;
static unsigned write_slot;
static uint32_t started, last_sent;
static bool paced;

void stream_poll(uint32_t now_ms)
{
    if (!video_requested()) {
        if (state == FILLING) capture_stop();
        state = IDLE;
        paced = false;
        return;
    }

    if (state == RETRY) {
        if (now_ms - started < RETRY_MS) return;
        state = IDLE;
    }
    if (state == IDLE) {
        started = now_ms;
        state = capture_start(frames[write_slot]) ? FILLING : RETRY;
        return;
    }
    if (state == FILLING) {
        capture_status_t status = capture_status();
        if (status == CAPTURE_PENDING && now_ms - started < CAPTURE_TIMEOUT_MS) return;
        if (status != CAPTURE_DONE) {
            capture_stop();
            started = now_ms;
            state = RETRY;
            return;
        }
        state = READY;
    }
    if (video_busy() || (paced && now_ms - last_sent < VIDEO_PERIOD_MS)) return;
    if (video_submit(frames[write_slot])) {
        last_sent = now_ms;
        paced = true;
        write_slot ^= 1U;
        state = IDLE;
    }
}
