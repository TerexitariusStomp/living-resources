// SPDX-License-Identifier: AGPL-3.0-or-later
/* Initializes the Wi-Fi driver in STA mode with the regulatory country
 * pinned to the market-matrix domain. No SSID/join here — credentials
 * arrive via provisioning; this just locks the RF domain. */

#include "wifi_lock.h"

#include <string.h>

#include "esp_event.h"
#include "esp_netif.h"
#include "esp_wifi.h"

bool wifi_lock_init(const char country_iso[3])
{
    if (!country_iso) { return false; }
    if (esp_netif_init() != ESP_OK) { return false; }
    if (esp_event_loop_create_default() != ESP_OK &&
        esp_event_loop_create_default() != ESP_ERR_INVALID_STATE) {
        return false;
    }
    esp_netif_create_default_wifi_sta();

    wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT();
    if (esp_wifi_init(&cfg) != ESP_OK) { return false; }

    wifi_country_t country = {
        .schan = 1,
        .nchan = 13,
        .policy = WIFI_COUNTRY_POLICY_MANUAL,
    };
    memcpy(country.cc, country_iso, 2);
    country.cc[2] = '\0';
    if (esp_wifi_set_country(&country) != ESP_OK) { return false; }
    return esp_wifi_set_mode(WIFI_MODE_STA) == ESP_OK;
}
