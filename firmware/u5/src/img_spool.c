// SPDX-License-Identifier: AGPL-3.0-or-later
#include "img_spool.h"

#include <stdio.h>
#include <string.h>

#include "rtc_rx8900.h"

bool img_spool_path(char *out, uint8_t cap, uint32_t epoch_s)
{
    if (!out || cap < 28u || !epoch_s) { return false; }
    rtc_time_t t;
    if (!rtc_epoch_to_time(epoch_s, &t)) { return false; }
    int n = snprintf(out, cap, "img/%04u%02u%02u/%02u%02u%02u.jpg",
                     t.year, t.month, t.day, t.hour, t.minute, t.second);
    return n > 0 && n < cap;
}

#if defined(STM32U575xx)

#include "ff.h"
#include "sd_capacity.h"
#include "sd_spool.h"

bool img_spool_write(uint32_t epoch_s, const uint8_t *jpeg, uint32_t len)
{
    if (!jpeg || !len || len > 1024u * 1024u) { return false; }
    char path[32];
    if (!img_spool_path(path, sizeof path, epoch_s)) { return false; }
    FATFS *fs = sd_spool_fs();
    if (!fs) { return false; }
    /* Images share the card with audio; the same floor applies. Images
     * are small (tens of KB) so this almost never triggers for them —
     * but a full card must fail the write, never corrupt it. */
    if (!sd_capacity_ensure(2097152u)) { return false; }
    char dir[20];
    memcpy(dir, path, 12); dir[12] = 0;   /* "img/YYYYMMDD" */
    (void)f_mkdir("img");
    (void)f_mkdir(dir);
    /* Burst frames can land within the same wall-clock second; never
     * overwrite — walk a suffix until a fresh name appears. */
    FIL file;
    for (char suffix = 'a'; ; suffix++) {
        FILINFO probe;
        if (f_stat(path, &probe) != FR_OK) { break; }  /* name is free */
        if (suffix > 'z' || strlen(path) + 3u >= 32u) { return false; }
        /* "HHMMSS.jpg" -> "HHMMSS_x.jpg": insert before the dot */
        char *dot = 0;
        for (char *c = path; *c; c++) { if (*c == '.') { dot = c; } }
        if (!dot) { return false; }
        memmove(dot + 3, dot, 5);
        dot[0] = '_'; dot[1] = suffix;
    }
    if (f_open(&file, path, FA_CREATE_NEW | FA_WRITE) != FR_OK) {
        return false;
    }
    UINT written = 0;
    bool ok = f_write(&file, jpeg, len, &written) == FR_OK &&
              written == len && f_sync(&file) == FR_OK;
    return f_close(&file) == FR_OK && ok;
}

#else

bool img_spool_write(uint32_t e, const uint8_t *j, uint32_t l)
{
    (void)e; (void)j; (void)l;
    return false;
}

#endif
