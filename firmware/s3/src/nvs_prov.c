// SPDX-License-Identifier: AGPL-3.0-or-later
/* Provisioning record in the "ecocell" NVS namespace. Written at
 * provisioning time by tools/provision over the UART bridge; a record
 * with a bad magic or profile id is treated as unprovisioned. */

#include "nvs_prov.h"

#include <string.h>

#include "nvs_flash.h"
#include "nvs.h"

#define PROV_NS    "ecocell"
#define PROV_KEY   "prov"
#define PROV_MAGIC 0xEC0331u

static bool nvs_ready = false;

static bool nvs_ensure(void)
{
    if (nvs_ready) { return true; }
    esp_err_t err = nvs_flash_init();
    if (err == ESP_ERR_NVS_NO_FREE_PAGES ||
        err == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        /* Never silently erase manufacturing, calibration, consent, or
         * provisioning state. Recovery requires an explicit service action. */
        return false;
    }
    nvs_ready = (err == ESP_OK);
    return nvs_ready;
}

bool nvs_prov_load(s3_prov_record_t *rec)
{
    if (!rec || !nvs_ensure()) { return false; }
    nvs_handle_t h;
    if (nvs_open(PROV_NS, NVS_READONLY, &h) != ESP_OK) { return false; }
    size_t len = sizeof(*rec);
    esp_err_t err = nvs_get_blob(h, PROV_KEY, rec, &len);
    nvs_close(h);
    if (err != ESP_OK || len != sizeof(*rec) || rec->magic != PROV_MAGIC) {
        memset(rec, 0, sizeof(*rec));
        return false;
    }
    return true;
}

bool nvs_prov_save(const s3_prov_record_t *rec)
{
    if (!rec || !nvs_ensure()) { return false; }
    s3_prov_record_t tagged = *rec;
    tagged.magic = PROV_MAGIC;
    nvs_handle_t h;
    if (nvs_open(PROV_NS, NVS_READWRITE, &h) != ESP_OK) { return false; }
    esp_err_t err = nvs_set_blob(h, PROV_KEY, &tagged, sizeof(tagged));
    if (err == ESP_OK) { err = nvs_commit(h); }
    nvs_close(h);
    return err == ESP_OK;
}
