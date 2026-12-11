// SPDX-License-Identifier: AGPL-3.0-or-later
#include "cam_capture.h"

#include "esp_camera.h"
#include "esp_log.h"

/* PIN-MAP.csv copper-verified assignment, U_S3 rows 40-46. RESET/PWDN are
 * tied in hardware — see header note. */
#define CAM_PIN_XCLK   8
#define CAM_PIN_PCLK   11
#define CAM_PIN_VSYNC  12
#define CAM_PIN_HREF   13
#define CAM_PIN_SDA    14
#define CAM_PIN_SCL    21
#define CAM_PIN_D0     4
#define CAM_PIN_D1     5
#define CAM_PIN_D2     6
#define CAM_PIN_D3     7
#define CAM_PIN_D4     15
#define CAM_PIN_D5     16
#define CAM_PIN_D6     17
#define CAM_PIN_D7     18

static camera_fb_t *fb;
static bool camera_ready;

bool cam_capture_init(void)
{
    if (camera_ready) { return true; }
    camera_config_t c = {
        .pin_pwdn = -1,
        .pin_reset = -1,
        .pin_xclk = CAM_PIN_XCLK,
        .pin_sscb_sda = CAM_PIN_SDA,
        .pin_sscb_scl = CAM_PIN_SCL,
        .pin_d7 = CAM_PIN_D7,
        .pin_d6 = CAM_PIN_D6,
        .pin_d5 = CAM_PIN_D5,
        .pin_d4 = CAM_PIN_D4,
        .pin_d3 = CAM_PIN_D3,
        .pin_d2 = CAM_PIN_D2,
        .pin_d1 = CAM_PIN_D1,
        .pin_d0 = CAM_PIN_D0,
        .pin_vsync = CAM_PIN_VSYNC,
        .pin_href = CAM_PIN_HREF,
        .pin_pclk = CAM_PIN_PCLK,
        .xclk_freq_hz = 20000000,
        .ledc_timer = LEDC_TIMER_0,
        .ledc_channel = LEDC_CHANNEL_0,
        .pixel_format = PIXFORMAT_JPEG,
        /* SVGA evidence frames: small enough for the UART chunk path,
         * large enough for occupancy/phenology evidence. First-article
         * tuning item with real scene imagery. */
        .frame_size = FRAMESIZE_SVGA,
        .jpeg_quality = 12,
        .fb_count = 1,
        .fb_location = CAMERA_FB_IN_PSRAM,
        .grab_mode = CAMERA_GRAB_LATEST,
    };
    if (esp_camera_init(&c) != ESP_OK) {
        ESP_LOGW("cam", "sensor init failed (rail up? flex seated?)");
        return false;
    }
    camera_ready = true;
    return true;
}

size_t cam_capture_jpeg(const uint8_t **buf)
{
    if (!buf || !camera_ready) { return 0; }
    if (fb) { esp_camera_fb_return(fb); fb = NULL; }
    fb = esp_camera_fb_get();
    if (!fb) { return 0; }
    *buf = fb->buf;
    return fb->len;
}

void cam_capture_release(void)
{
    if (fb) {
        esp_camera_fb_return(fb);
        fb = NULL;
    }
}
