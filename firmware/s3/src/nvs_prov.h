// SPDX-License-Identifier: AGPL-3.0-or-later
/* NVS-backed provisioning record: radio profile, antenna, consent. */
#ifndef ECOCELL_S3_NVS_PROV_H
#define ECOCELL_S3_NVS_PROV_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint32_t hardware_rev;
    char radio_profile_id[64];
    char antenna_id[64];
    bool consent_signed;
    bool uplink_ready;
    char wifi_ssid[33];
    char wifi_pass[65];
    char endpoint_url[160];
    uint32_t magic;            /* validity tag */
} s3_prov_record_t;

bool nvs_prov_load(s3_prov_record_t *rec);
bool nvs_prov_save(const s3_prov_record_t *rec);

#endif
