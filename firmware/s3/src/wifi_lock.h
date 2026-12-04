// SPDX-License-Identifier: AGPL-3.0-or-later
/* Country-locked Wi-Fi bring-up: the market matrix picks the regulatory
 * domain; provisioning refuses to start Wi-Fi before that. */
#ifndef ECOCELL_S3_WIFI_LOCK_H
#define ECOCELL_S3_WIFI_LOCK_H

#include <stdbool.h>

bool wifi_lock_init(const char country_iso[3]);

#endif
