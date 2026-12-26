#include "lmcam/board.h"
#include "lmcam/capture.h"
#include "lmcam/stream.h"
#include "lmcam/video.h"

/* Visible over SWD, with no dependency on the display or optional modules. */
static volatile enum { CLOCK_START, SENSOR_PROBE, STREAM_READY } boot_state;

/* CMSIS startup invokes newlib init arrays with no hosted CRT. */
void _init(void) {}

int main(void)
{
    boot_state = CLOCK_START;
    if (!board_init()) for (;;) {}
    boot_state = SENSOR_PROBE;
    if (!capture_init()) for (;;) {}
    boot_state = STREAM_READY;
    for (;;) {
        video_poll(board_host_present());
        stream_poll(board_millis());
    }
}
