#include "lmcam/board.h"
#include "lmcam/video.h"
#include "tusb.h"

#include <string.h>

/* Development IDs only. Supply allocated IDs for a distributed device. */
#ifndef LMCAM_VID
#define LMCAM_VID 0xCAFE
#define LMCAM_PID 0x4080
#endif

enum {
    CONTROL = 0, STREAMING = 1, CAMERA = 1, OUTPUT = 2, EP_IN = 0x81,
    INTERVAL = 10000000 / VIDEO_FPS,
    BITRATE = VIDEO_FRAME_BYTES * 8 * VIDEO_FPS,
    VC_SIZE = TUD_VIDEO_DESC_CAMERA_TERM_LEN + TUD_VIDEO_DESC_OUTPUT_TERM_LEN,
    FRAME_SIZE = TUD_VIDEO_DESC_CS_VS_FRM_UNCOMPR_DISC_LEN + 4,
    VS_SIZE = TUD_VIDEO_DESC_CS_VS_FMT_UNCOMPR_LEN + FRAME_SIZE +
              TUD_VIDEO_DESC_CS_VS_COLOR_MATCHING_LEN,
    CONFIG_SIZE = TUD_CONFIG_DESC_LEN + TUD_VIDEO_DESC_IAD_LEN +
                  TUD_VIDEO_DESC_STD_VC_LEN + TUD_VIDEO_DESC_CS_VC_LEN + 1 + VC_SIZE +
                  2 * TUD_VIDEO_DESC_STD_VS_LEN + TUD_VIDEO_DESC_CS_VS_IN_LEN + 1 +
                  VS_SIZE + 7
};

static const tusb_desc_device_t device = {
    .bLength = sizeof(tusb_desc_device_t), .bDescriptorType = TUSB_DESC_DEVICE,
    .bcdUSB = 0x0200, .bDeviceClass = TUSB_CLASS_MISC,
    .bDeviceSubClass = MISC_SUBCLASS_COMMON, .bDeviceProtocol = MISC_PROTOCOL_IAD,
    .bMaxPacketSize0 = CFG_TUD_ENDPOINT0_SIZE,
    .idVendor = LMCAM_VID, .idProduct = LMCAM_PID, .bcdDevice = 0x0100,
    .iManufacturer = 1, .iProduct = 2, .bNumConfigurations = 1
};

static const uint8_t configuration[] = {
    TUD_CONFIG_DESCRIPTOR(1, 2, 0, CONFIG_SIZE, TUSB_DESC_CONFIG_ATT_SELF_POWERED, 2),
    TUD_VIDEO_DESC_IAD(CONTROL, 2, 0),
    TUD_VIDEO_DESC_STD_VC(CONTROL, 0, 0),
    TUD_VIDEO_DESC_CS_VC(VIDEO_BCD_1_50, VC_SIZE, 48000000, STREAMING),
    TUD_VIDEO_DESC_CAMERA_TERM(CAMERA, 0, 0, 0, 0, 0, 0),
    TUD_VIDEO_DESC_OUTPUT_TERM(OUTPUT, VIDEO_TT_STREAMING, 0, CAMERA, 0),
    TUD_VIDEO_DESC_STD_VS(STREAMING, 0, 0, 0),
    TUD_VIDEO_DESC_CS_VS_INPUT(1, VS_SIZE, EP_IN, 0, OUTPUT, 0, 0, 0, 0),
    TUD_VIDEO_DESC_CS_VS_FMT_UNCOMPR(1, 1, TUD_VIDEO_GUID_YUY2, 16, 1, 0, 0, 0, 0),
    // One discrete interval. The TinyUSB variadic macro counts bytes here.
    FRAME_SIZE, TUSB_DESC_CS_INTERFACE, VIDEO_CS_ITF_VS_FRAME_UNCOMPRESSED,
    1, 0, U16_TO_U8S_LE(VIDEO_WIDTH), U16_TO_U8S_LE(VIDEO_HEIGHT),
    U32_TO_U8S_LE(BITRATE), U32_TO_U8S_LE(BITRATE), U32_TO_U8S_LE(VIDEO_FRAME_BYTES),
    U32_TO_U8S_LE(INTERVAL), 1, U32_TO_U8S_LE(INTERVAL),
    TUD_VIDEO_DESC_CS_VS_COLOR_MATCHING(1, 1, 4),
    TUD_VIDEO_DESC_STD_VS(STREAMING, 1, 1, 0),
    TUD_VIDEO_DESC_EP_ISO(EP_IN, CFG_TUD_VIDEO_STREAMING_EP_BUFSIZE, 1)
};

_Static_assert(sizeof(configuration) == CONFIG_SIZE, "Invalid UVC descriptor length");
_Static_assert((CFG_TUD_VIDEO_STREAMING_EP_BUFSIZE - 2) * VIDEO_PERIOD_MS >= VIDEO_FRAME_BYTES,
               "Full-speed endpoint cannot carry the advertised format");
_Static_assert(CFG_TUD_VIDEO_STREAMING_EP_BUFSIZE <= 1023, "Full-speed packet too large");

uint8_t const *tud_descriptor_device_cb(void) { return (uint8_t const *)&device; }

uint8_t const *tud_descriptor_configuration_cb(uint8_t index)
{
    return index == 0 ? configuration : NULL;
}

uint16_t const *tud_descriptor_string_cb(uint8_t index, uint16_t langid)
{
    (void)langid;
#ifdef LMCAM_USB_PATTERN
    static const char *const strings[] = { "", "lmCam", "lmCam H743 USB TEST" };
#else
    static const char *const strings[] = { "", "lmCam", "lmCam H743 OV5640" };
#endif
    static uint16_t out[32];
    if (index >= sizeof(strings) / sizeof(strings[0])) return NULL;
    size_t n = 1;
    if (!index) {
        out[1] = 0x0409;
    } else {
        n = strlen(strings[index]);
        if (n > 31) n = 31;
        for (size_t i = 0; i < n; ++i) out[i + 1] = (uint8_t)strings[index][i];
    }
    out[0] = (TUSB_DESC_STRING << 8) | (uint16_t)(2 * (n + 1));
    return out;
}

static bool attached, sending;

void OTG_FS_IRQHandler(void) { tud_int_handler(0); }
uint32_t tusb_time_millis_api(void) { return board_millis(); }

void tud_video_frame_xfer_complete_cb(uint_fast8_t control, uint_fast8_t stream)
{
    (void)control;
    (void)stream;
    sending = false;
}

void video_poll(bool vbus)
{
    if (!vbus || !attached) {
        attached = false;
        sending = false;
        // Finish any partial teardown before retrying a new session.
        if (tusb_inited() && !tusb_deinit(0)) return;
        if (!vbus) return;
        const tusb_rhport_init_t config = { .role = TUSB_ROLE_DEVICE, .speed = TUSB_SPEED_FULL };
        attached = tusb_init(0, &config);
        if (!attached) return;
    }
    tud_task();
    if (!tud_mounted() || !tud_video_n_streaming(0, 0)) sending = false;
}

bool video_requested(void)
{
    return attached && tud_ready() && tud_video_n_streaming(0, 0);
}

bool video_busy(void) { return sending; }

bool video_submit(uint8_t *frame)
{
    if (sending || !video_requested()) return false;
    sending = tud_video_n_frame_xfer(0, 0, frame, VIDEO_FRAME_BYTES);
    return sending;
}
