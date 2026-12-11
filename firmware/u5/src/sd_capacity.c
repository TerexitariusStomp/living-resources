// SPDX-License-Identifier: AGPL-3.0-or-later
#include "sd_capacity.h"

#include <stdio.h>
#include <string.h>

uint8_t sd_capacity_pick_victims(uint32_t free_kb, uint32_t watermark_kb,
                                 const uint32_t day_kb[], uint8_t count,
                                 uint8_t victims[], uint8_t max_victims)
{
    if (!day_kb || !victims || free_kb >= watermark_kb || !count) {
        return 0;
    }
    /* Oldest-first selection: indices 0..count-1 are already chronological
     * because the caller enumerates directories in lexicographic order. */
    uint8_t n = 0;
    uint32_t projected = free_kb;
    for (uint8_t i = 0; i < count && n < max_victims; i++) {
        if (projected >= watermark_kb) { break; }
        victims[n++] = i;
        projected += day_kb[i];
    }
    return projected >= watermark_kb ? n : n; /* partial progress is still
        reported: deleting some days is better than deleting none */
}

#if defined(STM32U575xx)

#include "ff.h"
#include "sd_spool.h"

#define AUDIO_ROOT "0:/audio"
#define MAX_DAY_DIRS 64

/* Lexicographic compare-and-insert into a sorted array of 8-char names. */
static void insert_sorted(char names[][9], uint8_t *count, const char *name)
{
    if (*count >= MAX_DAY_DIRS) { return; }
    uint8_t i = *count;
    while (i > 0 && strcmp(names[i - 1], name) > 0) {
        memcpy(names[i], names[i - 1], 9);
        i--;
    }
    memcpy(names[i], name, 9);
    (*count)++;
}

static uint32_t dir_size_kb(const char *path)
{
    FF_DIR dir;
    FILINFO info;
    uint32_t bytes = 0;
    if (f_opendir(&dir, path) != FR_OK) { return 0; }
    while (f_readdir(&dir, &info) == FR_OK && info.fname[0]) {
        bytes += info.fsize;
    }
    f_closedir(&dir);
    return bytes / 1024u;
}

static void delete_dir_contents(const char *path)
{
    FF_DIR dir;
    FILINFO info;
    char victim[40];
    if (f_opendir(&dir, path) != FR_OK) { return; }
    while (f_readdir(&dir, &info) == FR_OK && info.fname[0]) {
        if (info.fattrib & AM_DIR) { continue; }
        size_t plen = strlen(path);
        size_t nlen = strlen(info.fname);
        if (plen + 1u + nlen >= sizeof(victim)) {
            continue;   /* unexpected long name: skip rather than truncate */
        }
        memcpy(victim, path, plen);
        victim[plen] = '/';
        memcpy(victim + plen + 1u, info.fname, nlen + 1u);
        f_unlink(victim);
    }
    f_closedir(&dir);
    f_unlink(path);   /* removes the now-empty directory */
}

bool sd_capacity_ensure(uint32_t watermark_kb)
{
    FATFS *fs = sd_spool_fs();
    if (!fs) { return false; }
    DWORD free_clusters = 0;
    FATFS *mounted = 0;
    if (f_getfree("0:", &free_clusters, &mounted) != FR_OK) { return false; }
    uint32_t free_kb = (uint32_t)(free_clusters * ((uint32_t)fs->csize)) *
                       512u / 1024u;
    if (free_kb >= watermark_kb) { return true; }

    /* Enumerate day directories oldest-first. */
    static char names[MAX_DAY_DIRS][9];
    uint8_t count = 0;
    FF_DIR dir;
    FILINFO info;
    if (f_opendir(&dir, AUDIO_ROOT) != FR_OK) {
        return free_kb >= watermark_kb;
    }
    while (f_readdir(&dir, &info) == FR_OK && info.fname[0]) {
        if (!(info.fattrib & AM_DIR)) { continue; }
        if (strlen(info.fname) != 8u) { continue; }  /* YYYYMMDD only */
        char name[9];
        memcpy(name, info.fname, 8);
        name[8] = '\0';
        insert_sorted(names, &count, name);
    }
    f_closedir(&dir);
    if (!count) { return false; }

    uint32_t day_kb[MAX_DAY_DIRS] = {0};
    for (uint8_t i = 0; i < count; i++) {
        char path[24];
        snprintf(path, sizeof(path), AUDIO_ROOT "/%s", names[i]);
        day_kb[i] = dir_size_kb(path);
    }
    uint8_t victims[MAX_DAY_DIRS];
    uint8_t nv = sd_capacity_pick_victims(free_kb, watermark_kb, day_kb,
                                          count, victims, MAX_DAY_DIRS);
    for (uint8_t v = 0; v < nv; v++) {
        char path[24];
        snprintf(path, sizeof(path), AUDIO_ROOT "/%s", names[victims[v]]);
        delete_dir_contents(path);
    }
    /* Re-measure rather than trusting arithmetic: FAT overhead and
     * cluster rounding make prediction optimistic. */
    if (f_getfree("0:", &free_clusters, &mounted) != FR_OK) { return false; }
    free_kb = (uint32_t)(free_clusters * ((uint32_t)fs->csize)) * 512u / 1024u;
    return free_kb >= watermark_kb;
}

#else

bool sd_capacity_ensure(uint32_t w) { (void)w; return false; }

#endif
