// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * EcoCell v3 ESP32-S3 transport/provisioning skeleton.
 * Sale baseline: ESP32-S3-WROOM-1-N8R2 + ESP-IDF.
 */

#include <stdbool.h>
#include <stdint.h>
#include <string.h>

#include "nvs_prov.h"
#include "u5_link.h"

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
           p->antenna_id;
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

int s3_entry(void)
{
    s3_state_t state = S3_STATE_LOCKED;
    s3_prov_record_t rec;
    s3_provision_t provision = {0};

    (void)u5_link_init();                       /* U5 interop uplink */
    if (nvs_prov_load(&rec)) {
        provision.hardware_rev = rec.hardware_rev;
        provision.radio_profile_id = rec.radio_profile_id;
        provision.antenna_id = rec.antenna_id;
        provision.regulatory_valid =
            rec.radio_profile_id[0] != '\0';
        provision.consent_signed = rec.consent_signed;
        provision.uplink_ready = rec.uplink_ready;
    }
    state = s3_next_state(&provision);
    (void)state;

    /* Still to land: country-locked Wi-Fi start (wifi_lock.c), RAK P2P
     * session via U5, camera service, LXMF/RNS uplink, OTA/recovery,
     * factory self-test, manifest/reporting.
     */
    return 0;
}
