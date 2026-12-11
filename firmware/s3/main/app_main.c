// SPDX-License-Identifier: AGPL-3.0-or-later
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

int s3_entry(void);

void app_main(void)
{
    for (;;) {
        (void)s3_entry();
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
