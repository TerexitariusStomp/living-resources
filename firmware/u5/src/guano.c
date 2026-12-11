// SPDX-License-Identifier: AGPL-3.0-or-later
#include "guano.h"

#include <stdarg.h>
#include <stdio.h>
#include <string.h>

/* Howard Hinnant's civil-from-days algorithm (public domain algorithm,
 * implemented here from first principles; no copied code). */
static void civil_from_epoch(uint32_t epoch_s, unsigned *y, unsigned *mo,
                             unsigned *d, unsigned *h, unsigned *mi,
                             unsigned *se)
{
    uint32_t days = epoch_s / 86400u;
    uint32_t rem = epoch_s % 86400u;
    *h = rem / 3600u;
    *mi = (rem % 3600u) / 60u;
    *se = rem % 60u;
    int64_t z = (int64_t)days + 719468;
    int64_t era = (z >= 0 ? z : z - 146096) / 146097;
    unsigned doe = (unsigned)(z - era * 146097);
    unsigned yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
    int64_t yy = (int64_t)yoe + era * 400;
    unsigned doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    unsigned mp = (5 * doy + 2) / 153;
    *d = doy - (153 * mp + 2) / 5 + 1;
    *mo = mp < 10 ? mp + 3 : mp - 9;
    *y = (unsigned)(yy + (*mo <= 2));
}

static size_t emit(char *out, size_t cap, size_t pos, const char *fmt, ...)
{
    if (pos >= cap) { return 0; }
    va_list ap;
    va_start(ap, fmt);
    int n = vsnprintf(out + pos, cap - pos, fmt, ap);
    va_end(ap);
    if (n < 0 || (size_t)n >= cap - pos) { return 0; }
    return pos + (size_t)n;
}

static bool latlon_valid(int32_t e7)
{
    return e7 >= -1800000000 && e7 <= 1800000000;
}

size_t guano_write(const guano_meta_t *m, char *out, size_t cap)
{
    if (!m || !out || cap < 64 || m->epoch_ms > 999u || m->sample_rate == 0 ||
        m->sample_rate > 384000u || !latlon_valid(m->lat_e7) ||
        !latlon_valid(m->lon_e7) || m->clock_source > 3u) {
        return 0;
    }
    size_t pos = 0;
    pos = emit(out, cap, pos, "GUANO|Version: 1.0\n");
    if (!pos) { return 0; }
    pos = emit(out, cap, pos, "Make: %s\nModel: %s\nFirmware Version: %s\n",
               m->make, m->model, m->firmware);
    if (!pos) { return 0; }
    pos = emit(out, cap, pos, "EcoCell|Node ID: %s\n", m->node_id);
    if (!pos) { return 0; }
    if (m->epoch_s) {
        unsigned y, mo, d, h, mi, se;
        civil_from_epoch(m->epoch_s, &y, &mo, &d, &h, &mi, &se);
        pos = emit(out, cap, pos,
                   "Timestamp: %04u-%02u-%02u %02u:%02u:%02u UTC\n",
                   y, mo, d, h, mi, se);
        if (!pos) { return 0; }
        if (m->epoch_ms) {
            pos = emit(out, cap, pos, "EcoCell|Timestamp ms: %u\n",
                       (unsigned)m->epoch_ms);
            if (!pos) { return 0; }
        }
    }
    if (m->lat_e7 || m->lon_e7) {
        pos = emit(out, cap, pos, "Loc Position: %d.%07d %d.%07d\n",
                   (int)(m->lat_e7 / 10000000),
                   (int)(m->lat_e7 < 0 ? -m->lat_e7 % 10000000 : m->lat_e7 % 10000000),
                   (int)(m->lon_e7 / 10000000),
                   (int)(m->lon_e7 < 0 ? -m->lon_e7 % 10000000 : m->lon_e7 % 10000000));
        if (!pos) { return 0; }
    }
    pos = emit(out, cap, pos, "Samplerate: %lu\n", (unsigned long)m->sample_rate);
    if (!pos) { return 0; }
    pos = emit(out, cap, pos, "Gain: %u.%u\n",
               (unsigned)(m->gain_x10 / 10u), (unsigned)(m->gain_x10 % 10u));
    if (!pos) { return 0; }
    if (m->temp_c100 != (int16_t)0x8000) {
        pos = emit(out, cap, pos, "Temperature Ext: %d.%02d\n",
                   (int)(m->temp_c100 / 100),
                   (int)(m->temp_c100 < 0 ? -(m->temp_c100 % 100) : m->temp_c100 % 100));
        if (!pos) { return 0; }
    }
    pos = emit(out, cap, pos, "EcoCell|Clock Source: %u\n",
               (unsigned)m->clock_source);
    return pos;
}
