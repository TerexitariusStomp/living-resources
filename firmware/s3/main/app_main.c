// SPDX-License-Identifier: AGPL-3.0-or-later
/* ESP-IDF entry point for the EcoCell v3 transport/provisioning image. */

int s3_entry(void);

void app_main(void)
{
    (void)s3_entry();
}
