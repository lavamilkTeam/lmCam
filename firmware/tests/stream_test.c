#include "lmcam/capture.h"
#include "lmcam/stream.h"
#include "lmcam/video.h"

#include <assert.h>
#include <stdio.h>

static bool requested, fail_start, reject_usb;
static uint8_t *capturing, *in_flight;
static capture_status_t status;
static unsigned starts, stops, transfers;

bool video_requested(void) { return requested; }
bool video_busy(void) { return in_flight != NULL; }

bool video_submit(uint8_t *frame)
{
    assert(requested && !in_flight && !capturing);
    assert(frame[0] == 0xaa && frame[VIDEO_FRAME_BYTES - 1] == 0x55);
    if (reject_usb) return false;
    in_flight = frame;
    transfers++;
    return true;
}

bool capture_start(uint8_t *destination)
{
    assert(requested && !capturing && destination != in_flight);
    assert((uintptr_t)destination % 32 == 0);
    starts++;
    if (fail_start) return false;
    capturing = destination;
    status = CAPTURE_PENDING;
    return true;
}

void capture_stop(void)
{
    assert(capturing);
    capturing = NULL;
    stops++;
}

capture_status_t capture_status(void)
{
    assert(capturing);
    if (status == CAPTURE_DONE) {
        capturing[0] = 0xaa;
        capturing[VIDEO_FRAME_BYTES - 1] = 0x55;
        capturing = NULL;
    }
    return status;
}

static void pacing_and_backpressure(void)
{
    stream_poll(0);
    assert(!starts);
    requested = true;
    stream_poll(1);
    uint8_t *first = capturing;
    status = CAPTURE_DONE;
    stream_poll(2);
    assert(in_flight == first && transfers == 1);
    stream_poll(3);
    uint8_t *second = capturing;
    assert(second && second != first);
    status = CAPTURE_DONE;
    stream_poll(4);
    stream_poll(2 + VIDEO_PERIOD_MS);
    assert(!capturing && in_flight == first && transfers == 1);
    in_flight = NULL;
    reject_usb = true;
    stream_poll(1000);
    assert(transfers == 1 && starts == 2);
    reject_usb = false;
    stream_poll(1001);
    assert(transfers == 2 && in_flight == second);
    stream_poll(1002);
    assert(capturing == first);
    status = CAPTURE_DONE;
    in_flight = NULL;
    stream_poll(1000 + VIDEO_PERIOD_MS);
    assert(transfers == 2);
    stream_poll(1001 + VIDEO_PERIOD_MS);
    assert(in_flight == first && transfers == 3);
    in_flight = NULL;
    stream_poll(2000);
    requested = false;
    stream_poll(2001);
    assert(stops == 1 && !capturing);
}

static void error_recovery(void)
{
    requested = true;
    fail_start = true;
    stream_poll(2100);
    fail_start = false;
    stream_poll(2149);
    assert(!capturing);
    stream_poll(2150);
    assert(capturing);
    status = CAPTURE_ERROR;
    stream_poll(2151);
    assert(stops == 2 && !capturing);
    stream_poll(2201);
    stream_poll(2700);
    assert(capturing);
    stream_poll(2701);
    assert(stops == 3 && !capturing);
    requested = false;
    stream_poll(2702);
}

static void wrap_and_resume(void)
{
    requested = true;
    stream_poll(UINT32_MAX - 10);
    status = CAPTURE_DONE;
    stream_poll(UINT32_MAX - 9);
    assert(transfers == 4);
    stream_poll(UINT32_MAX - 8);
    status = CAPTURE_DONE;
    in_flight = NULL;
    stream_poll(VIDEO_PERIOD_MS - 11);
    assert(transfers == 4);
    stream_poll(VIDEO_PERIOD_MS - 10);
    assert(transfers == 5);
    requested = false;
    stream_poll(VIDEO_PERIOD_MS);
    requested = true;
    stream_poll(VIDEO_PERIOD_MS + 1);
    assert(capturing && capturing != in_flight);
    in_flight = NULL;
    status = CAPTURE_DONE;
    stream_poll(VIDEO_PERIOD_MS + 2);
    assert(transfers == 6);
}

int main(void)
{
    pacing_and_backpressure();
    error_recovery();
    wrap_and_resume();
    puts("stream tests passed");
    return 0;
}
