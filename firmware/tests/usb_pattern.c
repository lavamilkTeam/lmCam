/* Link-time substitute for the camera during USB-only bring-up. */
#include "lmcam/capture.h"
#include "lmcam/video.h"

#include <string.h>

static unsigned offset;
static capture_status_t status;

bool capture_init(void)
{
    offset = 0;
    status = CAPTURE_PENDING;
    return true;
}

bool capture_start(uint8_t *destination)
{
    // Limited-range YUY2. Shift all eight bars by eight pixels per frame.
    static const uint8_t bars[8][4] = {
        {235, 128, 235, 128}, {210, 16, 210, 146},
        {170, 166, 170, 16}, {145, 54, 145, 34},
        {106, 202, 106, 222}, {81, 90, 81, 240},
        {41, 240, 41, 110}, {16, 128, 16, 128},
    };
    _Static_assert(VIDEO_WIDTH % 16 == 0, "Each colour needs whole pixel pairs");
    const unsigned stride = VIDEO_WIDTH * 2;
    for (unsigned x = 0; x < VIDEO_WIDTH; x += 2) {
        unsigned bar = ((x + offset) % VIDEO_WIDTH) / (VIDEO_WIDTH / 8);
        memcpy(destination + x * 2, bars[bar], 4);
    }
    for (unsigned y = 1; y < VIDEO_HEIGHT; ++y) {
        memcpy(destination + y * stride, destination, stride);
    }
    offset = (offset + 8) % VIDEO_WIDTH;
    status = CAPTURE_DONE;
    return true;
}

capture_status_t capture_status(void) { return status; }
void capture_stop(void) { status = CAPTURE_ERROR; }
