// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * EcoCell v3 ESP32-S3 transport/provisioning skeleton.
 * v3.2 engineering candidate: bare ESP32-S3FH4R2 + ESP-IDF.
 */

#include <stdbool.h>
#include <stdint.h>
#include <string.h>

#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "nvs_prov.h"
#include "upload.h"
#include "wifi_lock.h"
#include "cam_capture.h"
#include "u5_link.h"
#include "v3_chunk.h"
#include "v3_telemetry2.h"
#include "v3_telemetry.h"

typedef enum {
    S3_STATE_LOCKED = 0,
    S3_STATE_PROVISIONING,
    S3_STATE_ONLINE,
    S3_STATE_DEGRADED,
    S3_STATE_RF_BLOCKED,
} s3_state_t;

typedef struct {
    uint32_t hardware_rev;
    const char *radio_profile_id;
    const char *antenna_id;
    const char *market;
    bool regulatory_valid;
    bool consent_signed;
    bool uplink_ready;
} s3_provision_t;

static bool s3_radio_allowed(const s3_provision_t *p)
{
    return p && p->regulatory_valid && p->radio_profile_id &&
           p->radio_profile_id[0] && p->antenna_id && p->antenna_id[0];
}

static s3_state_t s3_next_state(const s3_provision_t *p)
{
    if (!s3_radio_allowed(p)) {
        return S3_STATE_RF_BLOCKED;
    }
    if (!p->consent_signed) {
        return S3_STATE_PROVISIONING;
    }
    return p->uplink_ready ? S3_STATE_ONLINE : S3_STATE_DEGRADED;
}

static const char *TAG = "ecocell-s3";

static bool telemetry_frame_valid(uint8_t kind, const uint8_t *payload,
                                  size_t length)
{
    if (kind == V3_TLM_KIND_ENV) {
        v3_env_record_t record;
        return v3_env_record_decode(payload, length, &record);
    }
    if (kind == V3_TLM_KIND_POWER) {
        v3_power_record_t record;
        return v3_power_record_decode(payload, length, &record);
    }
    return false;
}

int s3_entry(void)
{
    s3_state_t state = S3_STATE_LOCKED;
    s3_prov_record_t rec = {0};
    s3_provision_t provision = {0};

    if (!u5_link_init()) {
        ESP_LOGE(TAG, "U5 UART initialization failed");
        return -1;
    }
    if (nvs_prov_load(&rec)) {
        provision.hardware_rev = rec.hardware_rev;
        provision.radio_profile_id = rec.radio_profile_id;
        provision.antenna_id = rec.antenna_id;
        /* A stored profile name is not authorization. This candidate has no
         * signed market-profile verifier or approved sale radio configuration. */
        provision.regulatory_valid = false;
        provision.consent_signed = rec.consent_signed;
        provision.uplink_ready = rec.uplink_ready;
    }
    state = s3_next_state(&provision);
    if (state == S3_STATE_RF_BLOCKED) {
        ESP_LOGW(TAG, "radio transmit disabled: no signed approved profile");
    }

    /* Country lock rides the provisioning market; absent provisioning
     * means no Wi-Fi at all, which is the correct fail-closed posture. */
    bool wifi_ready = false;
    if (rec.wifi_ssid[0] && rec.endpoint_url[0]) {
        wifi_ready = wifi_lock_init("US");
    }

    uint8_t payload[U5_LINK_MAX_PAYLOAD];
    uint32_t accepted = 0;
    uint32_t cycles = 0;
    for (;;) {
        cycles++;
        if (wifi_ready && (cycles % 60u) == 0u) {
            if (upload_cycle(rec.wifi_ssid, rec.wifi_pass,
                             rec.endpoint_url)) {
                ESP_LOGI(TAG, "telemetry batch delivered to edge");
            }
        }
        uint8_t kind = 0;
        int length = u5_link_recv(&kind, payload, sizeof(payload), 1000);
        if (length <= 0) { continue; }

        if (kind == V3_TLM_KIND_CAM_PWR_REQ) {
            /* The U5 has switched the camera rail on and asks for one
             * frame — or a burst: payload[0] is the frame count when the
             * request carries a body, 1 when empty. Burst frames stream
             * back-to-back as independent chunk objects. */
            uint8_t frames = 1;
            if (length >= 1 && payload[0] >= 1 && payload[0] <= 5) {
                frames = payload[0];
            }
            if (!cam_capture_init()) { continue; }
            for (uint8_t shot = 0; shot < frames; shot++) {
            const uint8_t *jpg = NULL;
            size_t jpg_len = cam_capture_jpeg(&jpg);
            if (!jpg_len) { cam_capture_release(); break; }
            /* Object id: rolling counter; the U5 names the file from its
             * own disciplined clock, so no time sync is needed here. */
            static uint32_t object_id;
            object_id++;
            uint16_t data_per = U5_LINK_MAX_PAYLOAD - V3_CHUNK_HDR;
            uint16_t count = (uint16_t)((jpg_len + data_per - 1) / data_per);
            uint8_t chunk_pl[U5_LINK_MAX_PAYLOAD];
            for (uint16_t seq = 0; seq < count; seq++) {
                size_t off = (size_t)seq * data_per;
                uint16_t n = (uint16_t)((jpg_len - off) > data_per
                                        ? data_per : (jpg_len - off));
                size_t pl = v3_chunk_encode(chunk_pl, sizeof(chunk_pl),
                                            object_id, seq, count,
                                            (uint32_t)jpg_len,
                                            jpg + off, n);
                if (!pl || u5_link_send(V3_TLM_KIND_IMG_CHUNK,
                                        chunk_pl, pl) < 0) {
                    break;   /* U5 times out and drops the partial object */
                }
            }
            }
            cam_capture_release();
            continue;
        }

        if (!telemetry_frame_valid(kind, payload, (size_t)length)) {
            ESP_LOGW(TAG, "discarding invalid telemetry frame kind=%u len=%d",
                     (unsigned)kind, length);
            continue;
        }
        accepted++;
        upload_ring_push(kind, payload, (uint16_t)length);
        if (accepted == 1 || (accepted % 60u) == 0) {
            ESP_LOGI(TAG,
                     "validated %lu local telemetry frames; radio remains blocked",
                     (unsigned long)accepted);
        }
    }
}
