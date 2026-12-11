// SPDX-License-Identifier: AGPL-3.0-or-later
#include "upload.h"

#include <string.h>

#include "esp_event.h"
#include "esp_http_client.h"
#include "esp_log.h"
#include "esp_wifi.h"
#include "freertos/FreeRTOS.h"
#include "freertos/event_groups.h"

/* Ring: 96 records x 244 max frame body. At ~4 records/minute this covers
 * 24 minutes of outage; older science is on the U5 SD regardless. */
#define RING_MAX_RECORDS 96u
#define RING_RECORD_CAP  244u

static uint8_t ring[RING_MAX_RECORDS][RING_RECORD_CAP];
static uint16_t ring_len[RING_MAX_RECORDS];
static uint8_t ring_head;   /* next write */
static uint8_t ring_count;

void upload_ring_push(uint8_t kind, const uint8_t *payload, uint16_t len)
{
    if (!payload || !len || len + 3u > RING_RECORD_CAP) { return; }
    ring[ring_head][0] = kind;
    ring[ring_head][1] = (uint8_t)(len & 0xffu);
    ring[ring_head][2] = (uint8_t)(len >> 8);
    memcpy(ring[ring_head] + 3, payload, len);
    ring_len[ring_head] = (uint16_t)(len + 3u);
    ring_head = (uint8_t)((ring_head + 1u) % RING_MAX_RECORDS);
    if (ring_count < RING_MAX_RECORDS) { ring_count++; }
}

size_t upload_ring_count(void)
{
    return ring_count;
}

#define WIFI_CONNECTED_BIT BIT0
#define WIFI_FAIL_BIT      BIT1

static EventGroupHandle_t wifi_events;

static void wifi_handler(void *arg, esp_event_base_t base, int32_t id,
                         void *data)
{
    (void)arg; (void)data;
    if (base == WIFI_EVENT && id == WIFI_EVENT_STA_START) {
        esp_wifi_connect();
    } else if (base == WIFI_EVENT && id == WIFI_EVENT_STA_DISCONNECTED) {
        xEventGroupSetBits(wifi_events, WIFI_FAIL_BIT);
    } else if (base == IP_EVENT && id == IP_EVENT_STA_GOT_IP) {
        xEventGroupSetBits(wifi_events, WIFI_CONNECTED_BIT);
    }
}

/* Serialize the ring oldest-first into out; returns byte count. */
static size_t ring_serialize(uint8_t *out, size_t cap)
{
    size_t off = 0;
    uint8_t idx = (uint8_t)((ring_head + RING_MAX_RECORDS - ring_count) %
                            RING_MAX_RECORDS);
    for (uint8_t i = 0; i < ring_count; i++) {
        uint16_t n = ring_len[idx];
        if (off + n > cap) { break; }
        memcpy(out + off, ring[idx], n);
        off += n;
        idx = (uint8_t)((idx + 1u) % RING_MAX_RECORDS);
    }
    return off;
}

bool upload_cycle(const char *ssid, const char *pass, const char *url)
{
    if (!ssid || !ssid[0] || !url || !url[0] || !ring_count) { return false; }
    if (!wifi_events) {
        wifi_events = xEventGroupCreate();
        if (!wifi_events) { return false; }
        esp_event_handler_register(WIFI_EVENT, ESP_EVENT_ANY_ID,
                                   wifi_handler, NULL);
        esp_event_handler_register(IP_EVENT, IP_EVENT_STA_GOT_IP,
                                   wifi_handler, NULL);
    }
    xEventGroupClearBits(wifi_events, WIFI_CONNECTED_BIT | WIFI_FAIL_BIT);

    wifi_config_t cfg = {0};
    strncpy((char *)cfg.sta.ssid, ssid, sizeof(cfg.sta.ssid) - 1);
    if (pass) {
        strncpy((char *)cfg.sta.password, pass, sizeof(cfg.sta.password) - 1);
    }
    if (esp_wifi_set_config(WIFI_IF_STA, &cfg) != ESP_OK ||
        esp_wifi_start() != ESP_OK) {
        return false;
    }
    EventBits_t bits = xEventGroupWaitBits(wifi_events,
                                           WIFI_CONNECTED_BIT | WIFI_FAIL_BIT,
                                           pdFALSE, pdFALSE,
                                           pdMS_TO_TICKS(12000));
    if (!(bits & WIFI_CONNECTED_BIT)) {
        esp_wifi_stop();
        return false;
    }

    /* Batch holds the whole ring by construction, so a 2xx
     * means everything in flight was delivered — partial-batch
     * ambiguity cannot exist. 24 KiB static. */
    static uint8_t batch[RING_MAX_RECORDS * RING_RECORD_CAP];
    size_t bytes = ring_serialize(batch, sizeof(batch));
    esp_http_client_config_t http = {
        .url = url,
        .method = HTTP_METHOD_POST,
        .timeout_ms = 10000,
    };
    bool delivered = false;
    esp_http_client_handle_t client = esp_http_client_init(&http);
    if (client) {
        esp_http_client_set_header(client, "Content-Type",
                                   "application/octet-stream");
        esp_http_client_set_post_field(client, (const char *)batch,
                                       (int)bytes);
        if (esp_http_client_perform(client) == ESP_OK) {
            int status = esp_http_client_get_status_code(client);
            if (status >= 200 && status < 300) {
                ring_count = 0;
                ring_head = 0;
                delivered = true;
            }
        }
        esp_http_client_cleanup(client);
    }
    esp_wifi_stop();
    return delivered;
}
