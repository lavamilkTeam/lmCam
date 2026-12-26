#include "lmcam/capture.h"
#include "lmcam/video.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

int main(void)
{
    static uint8_t frame[VIDEO_FRAME_BYTES + 2];
    uint8_t first[VIDEO_WIDTH * 2];
    uint8_t *pixels = &frame[1];
    frame[0] = frame[sizeof(frame) - 1] = 0xaa;
    assert(capture_init() && capture_start(pixels));
    assert(capture_status() == CAPTURE_DONE);
    memcpy(first, pixels, sizeof(first));
    assert(first[0] == 235 && first[1] == 128);
    assert(first[80] == 210 && first[81] == 16 && first[83] == 146);
    assert(first[sizeof(first) - 2] == 16 && first[sizeof(first) - 1] == 128);
    for (unsigned i = 1; i <= VIDEO_WIDTH / 8; ++i) {
        assert(capture_start(pixels) && capture_status() == CAPTURE_DONE);
        for (unsigned j = 0; j < sizeof(first); ++j) {
            assert(pixels[j] == first[(j + i * 16) % sizeof(first)]);
        }
        for (unsigned y = 1; y < VIDEO_HEIGHT; ++y) {
            assert(!memcmp(pixels, pixels + y * sizeof(first), sizeof(first)));
        }
        assert(frame[0] == 0xaa && frame[sizeof(frame) - 1] == 0xaa);
    }
    capture_stop();
    assert(capture_status() != CAPTURE_DONE);
    assert(capture_init() && capture_start(pixels));
    assert(!memcmp(first, pixels, sizeof(first)));
    puts("USB-only test pattern passed");
    return 0;
}
