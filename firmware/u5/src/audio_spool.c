// SPDX-License-Identifier: AGPL-3.0-or-later
#include "audio_spool.h"

#include <stdio.h>
#include <string.h>

#include "rtc_rx8900.h"
#include "sd_capacity.h"
#include "sd_spool.h"
#include "wav.h"

bool audio_spool_path(char *out, uint8_t cap, uint32_t epoch_s)
{
    if (!out || cap < 32u || !epoch_s) { return false; }
    rtc_time_t t;
    if (!rtc_epoch_to_time(epoch_s, &t)) { return false; }
    int n = snprintf(out, cap, "audio/%04u%02u%02u/%02u%02u%02u.wav",
                     t.year, t.month, t.day, t.hour, t.minute, t.second);
    return n > 0 && n < cap;
}

#if defined(STM32U575xx)

#include "ff.h"
#include "wav.h"

static FIL audio_file;
static bool file_open;
static uint32_t data_bytes;
static uint32_t wav_rate;


bool audio_spool_open(uint32_t epoch_s, uint32_t sample_rate)
{
    if (file_open) { return false; }
    char path[32];
    if (!audio_spool_path(path, sizeof path, epoch_s)) { return false; }
    char dir[16];
    memcpy(dir, path, 15); dir[15] = 0; /* "audio/YYYYMMDD" */
    FATFS *fs = sd_spool_fs();
    if (!fs) { return false; }
    /* Capacity floor: keep ~2 GiB free (worst-duty day is ~2.7 GB, so
     * deletion runs about daily at full load). Refusing to open is
     * deliberate — a full card corrupts nothing and the skip is visible
     * in the recording gap itself. */
    if (!sd_capacity_ensure(2097152u) /* 2 GiB in KB */) { return false; }
    (void)f_mkdir("audio");
    (void)f_mkdir(dir);
    if (f_open(&audio_file, path, FA_CREATE_ALWAYS | FA_WRITE) != FR_OK) {
        return false;
    }
    wav_fmt_t fmt = { .sample_rate = sample_rate, .channels = 1,
                      .bits_per_sample = 16 };
    uint8_t hdr[WAV_HEADER_BYTES];
    UINT written = 0;
    if (!wav_header_encode(hdr, &fmt, 0) ||
        f_write(&audio_file, hdr, WAV_HEADER_BYTES, &written) != FR_OK ||
        written != WAV_HEADER_BYTES) {
        f_close(&audio_file);
        return false;
    }
    data_bytes = 0;
    wav_rate = sample_rate;
    file_open = true;
    return true;
}

bool audio_spool_write(const int16_t *samples, uint32_t count)
{
    if (!file_open || !samples || !count) { return false; }
    UINT written = 0;
    UINT want = (UINT)(count * 2u);
    if (f_write(&audio_file, samples, want, &written) != FR_OK ||
        written != want) {
        return false;
    }
    data_bytes += written;
    return true;
}

bool audio_spool_close(const guano_meta_t *meta)
{
    if (!file_open) { return false; }
    bool ok = true;
    /* append the guan chunk at end of stream per spec */
    char body[1024];
    size_t body_len = meta ? guano_write(meta, body, sizeof body) : 0;
    if (body_len) {
        uint8_t chunk[1200];
        size_t chunk_len = wav_guano_chunk_encode(chunk, sizeof chunk, body, body_len);
        UINT written = 0;
        if (chunk_len &&
            (f_write(&audio_file, chunk, (UINT)chunk_len, &written) != FR_OK ||
             written != chunk_len)) {
            ok = false;
        }
    }
    /* finalize header sizes: data size excludes the guan chunk */
    uint8_t hdr[WAV_HEADER_BYTES];
    if (f_lseek(&audio_file, 0) == FR_OK &&
        f_read(&audio_file, hdr, WAV_HEADER_BYTES, &(UINT){0}) == FR_OK) {
        wav_finalize_patch(hdr, data_bytes);
        if (body_len) {
            /* RIFF size must cover the appended chunk too */
            uint32_t total = 36u + data_bytes + 8u + body_len + (body_len & 1u);
            hdr[4] = (uint8_t)total;
            hdr[5] = (uint8_t)(total >> 8);
            hdr[6] = (uint8_t)(total >> 16);
            hdr[7] = (uint8_t)(total >> 24);
        }
        if (f_lseek(&audio_file, 0) != FR_OK ||
            f_write(&audio_file, hdr, WAV_HEADER_BYTES, &(UINT){0}) != FR_OK) {
            ok = false;
        }
    } else {
        ok = false;
    }
    if (f_close(&audio_file) != FR_OK) { ok = false; }
    file_open = false;
    return ok;
}

bool audio_spool_active(void) { return file_open; }

#else

bool audio_spool_open(uint32_t e, uint32_t r) { (void)e; (void)r; return false; }
bool audio_spool_write(const int16_t *s, uint32_t c) { (void)s; (void)c; return false; }
bool audio_spool_close(const guano_meta_t *m) { (void)m; return false; }
bool audio_spool_active(void) { return false; }

#endif
