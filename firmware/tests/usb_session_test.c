/* Host-side UVC session exercise with TinyUSB's public device-controller API.
 * The fake controller moves bytes only. Timing, VBUS and IRQs need the board. */
#include "lmcam/board.h"
#include "lmcam/capture.h"
#include "lmcam/video.h"
#include "tusb.h"
#include "device/dcd.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

static uint8_t *packet;
static uint16_t count;
static uint8_t endpoint;
static bool pending, irq, connected, fail_once;
static unsigned starts, stops;
static uint8_t frame[VIDEO_FRAME_BYTES];

uint32_t board_millis(void) { return 0; }
void dcd_int_disable(uint8_t port) { assert(!port); irq = false; }
void dcd_int_enable(uint8_t port) { assert(!port); irq = true; }
void dcd_disconnect(uint8_t port) { assert(!port); connected = false; }
void dcd_int_handler(uint8_t port) { (void)port; assert(false); }
void dcd_set_address(uint8_t port, uint8_t addr) { (void)port; (void)addr; assert(false); }
void dcd_remote_wakeup(uint8_t port) { (void)port; assert(false); }
void dcd_sof_enable(uint8_t port, bool enable) { (void)port; (void)enable; }
void dcd_edpt_close_all(uint8_t port) { assert(!port); pending = false; }
void dcd_edpt_stall(uint8_t port, uint8_t ep) { (void)port; (void)ep; assert(false); }
void dcd_edpt_clear_stall(uint8_t port, uint8_t ep) { (void)port; (void)ep; }
bool dcd_edpt_open(uint8_t port, const tusb_desc_endpoint_t *ep)
{
    return !port && ep->bEndpointAddress == 0x81;
}
bool dcd_edpt_iso_alloc(uint8_t port, uint8_t ep, uint16_t max_size)
{
    return !port && ep == 0x81 && max_size == 800;
}
bool dcd_edpt_iso_activate(uint8_t port, const tusb_desc_endpoint_t *ep)
{
    return dcd_edpt_open(port, ep) && ep->wMaxPacketSize == 800;
}

bool dcd_init(uint8_t port, const tusb_rhport_init_t *config)
{
    assert(!port && !connected && !pending && starts == stops);
    assert(config->role == TUSB_ROLE_DEVICE && config->speed == TUSB_SPEED_FULL);
    starts++;
    connected = true;
    return true;
}

bool dcd_deinit(uint8_t port)
{
    assert(!port && !connected && !irq);
    if (fail_once) {
        fail_once = false;
        return false;
    }
    stops++;
    pending = false;
    return true;
}

bool dcd_edpt_xfer(uint8_t port, uint8_t ep, uint8_t *data, uint16_t length)
{
    assert(!port && connected && !pending);
    pending = true;
    endpoint = ep;
    count = length;
    packet = data;
    return true;
}

static void complete(void)
{
    assert(pending && irq && connected);
    pending = false;
    dcd_event_xfer_complete(0, endpoint, count, XFER_RESULT_SUCCESS, false);
    video_poll(true);
}

// Single-packet control data stage followed by zero-length status.
static void control(uint8_t type, uint8_t request, uint16_t value, uint16_t index,
                    void *data, uint16_t length)
{
    const tusb_control_request_t setup = {
        .bmRequestType = type, .bRequest = request,
        .wValue = value, .wIndex = index, .wLength = length,
    };
    uint8_t dir = type & 0x80;
    dcd_event_setup_received(0, (const uint8_t *)&setup, false);
    video_poll(true);
    if (length) {
        assert(pending && count == length && endpoint == dir);
        if (dir) memcpy(data, packet, length);
        else memcpy(packet, data, length);
        complete();
    }
    assert(pending && !count && endpoint == (dir ^ 0x80));
    complete();
}

static void start_session(bool select_alt_zero)
{
    video_poll(true);
    assert(irq && connected && !video_requested());
    dcd_event_bus_reset(0, TUSB_SPEED_FULL, false);
    video_poll(true);
    control(0, TUSB_REQ_SET_CONFIGURATION, 1, 0, NULL, 0);
    if (select_alt_zero) control(1, TUSB_REQ_SET_INTERFACE, 0, 1, NULL, 0);
    assert(tud_mounted() && !video_requested());
}

static void negotiate(void)
{
    uint8_t alt = 0xff;
    control(0x81, TUSB_REQ_GET_INTERFACE, 0, 1, &alt, 1);
    assert(alt == 0);
    video_probe_and_commit_control_t probe = {
        .bFormatIndex = 1, .bFrameIndex = 1, .dwFrameInterval = 10000000 / VIDEO_FPS,
    };
    control(0x21, VIDEO_REQUEST_SET_CUR, VIDEO_VS_CTL_PROBE << 8, 1, &probe, sizeof(probe));
    control(0xa1, VIDEO_REQUEST_GET_CUR, VIDEO_VS_CTL_PROBE << 8, 1, &probe, sizeof(probe));
    assert(probe.dwMaxVideoFrameSize == VIDEO_FRAME_BYTES);
    assert(probe.dwMaxPayloadTransferSize == 770);
    control(0x21, VIDEO_REQUEST_SET_CUR, VIDEO_VS_CTL_COMMIT << 8, 1, &probe, sizeof(probe));
    control(1, TUSB_REQ_SET_INTERFACE, 1, 1, NULL, 0);
    control(0x81, TUSB_REQ_GET_INTERFACE, 0, 1, &alt, 1);
    assert(alt == 1 && video_requested() && !video_busy());
}

static void send_frame(void)
{
    assert(capture_start(frame) && video_submit(frame));
    unsigned bytes = 0;
    for (unsigned i = 0; i < VIDEO_PERIOD_MS; i++) {
        assert(pending && endpoint == 0x81 && video_busy());
        assert(count == 770 && packet[0] == 2);
        assert(!!(packet[1] & 2) == (i + 1 == VIDEO_PERIOD_MS));
        assert(memcmp(frame + bytes, packet + 2, count - 2) == 0);
        bytes += count - 2;
        complete();
    }
    assert(bytes == VIDEO_FRAME_BYTES && !pending && !video_busy());
}

int main(void)
{
    assert(capture_init());
    video_poll(false);
    assert(!starts && !video_requested());
    for (unsigned i = 0; i < 8; ++i) {
        start_session(i % 2 == 0);
        negotiate();
        send_frame();
        if (i == 0) {
            // Stop and reopen the video interface without unplugging.
            control(1, TUSB_REQ_SET_INTERFACE, 0, 1, NULL, 0);
            assert(tud_mounted() && !video_requested() && !video_busy());
            negotiate();
            send_frame();
        }
        if (i == 2) {
            dcd_event_bus_signal(0, DCD_EVENT_SUSPEND, false);
            video_poll(true);
            assert(tud_suspended() && !video_requested() && !video_submit(frame));
            dcd_event_bus_signal(0, DCD_EVENT_RESUME, false);
            video_poll(true);
            assert(!tud_suspended() && video_requested());
            send_frame();
        }
        if (i == 4) {
            // A host port reset keeps VBUS present.
            dcd_event_bus_reset(0, TUSB_SPEED_FULL, false);
            video_poll(true);
            assert(!tud_mounted() && !video_requested());
            control(0, TUSB_REQ_SET_CONFIGURATION, 1, 0, NULL, 0);
            negotiate();
            send_frame();
        }
        if (i % 2) assert(video_submit(frame)); // Unplug mid-frame.
        fail_once = i == 3;
        video_poll(false);
        assert(!video_requested() && !video_busy() && !irq && !connected);
        if (i == 3) assert(tusb_inited()); // Teardown must be retried on replug.
        else assert(!tusb_inited());
    }
    assert(starts == 8 && stops == 8);
    puts("TinyUSB simulation passed: 8 attachments, 11 frames, alt/suspend/reset, "
         "4 mid-frame disconnects, 1 teardown retry");
    return 0;
}
