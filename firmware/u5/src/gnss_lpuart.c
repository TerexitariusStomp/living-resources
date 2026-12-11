// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * GNSS NMEA reader on LPUART1 (PG7/PG8 AF8, 115200 8N1). The v3.2 copper
 * connects the pins straight to GNSS TXD0/RXD0, so the STM32 USART TX/RX
 * pin-swap feature is required: PG7 becomes RX and PG8 becomes TX.
 * GGA parse is minimal: validity, lat/lon (deg * 1e7), satellite count,
 * HDOP — enough for fix gating and timestamp discipline.
 */

#include "gnss_lpuart.h"

#include <stdio.h>

#include <stdlib.h>
#include <string.h>

#if defined(STM32U575xx)
#include "uartx.h"
static u5_uart_t gnss;
#endif

bool gnss_lpuart_init(void)
{
#if defined(STM32U575xx)
    return u5_uart_init_swapped(&gnss, LPUART1, 115200,
                        GPIOG, GPIO_PIN_7, GPIOG, GPIO_PIN_8,
                        GPIO_AF8_LPUART1);
#else
    return false;
#endif
}

int gnss_read_nmea(char *buf, uint16_t max, uint32_t to_ms)
{
#if defined(STM32U575xx)
    return u5_uart_read_line(&gnss, buf, max, to_ms);
#else
    (void)buf; (void)max; (void)to_ms;
    return -1;
#endif
}

/* ddmm.mmmm -> deg * 1e7. Latitude/longitude sign is carried by the
 * hemisphere field, not by the numeric field. */
static int32_t nmea_deg(const char *f)
{
    if (!f || !*f) { return 0; }
    double v = strtod(f, NULL);
    int deg = (int)(v / 100.0);
    double min = v - (double)deg * 100.0;
    double dec = (double)deg + min / 60.0;
    return (int32_t)(dec * 1e7 + 0.5);
}

static int hex_digit(char c)
{
    if (c >= '0' && c <= '9') { return c - '0'; }
    if (c >= 'A' && c <= 'F') { return c - 'A' + 10; }
    if (c >= 'a' && c <= 'f') { return c - 'a' + 10; }
    return -1;
}

bool gnss_nmea_checksum_valid(const char *nmea)
{
    if (!nmea || nmea[0] != '$') { return false; }
    uint8_t crc = 0;
    const char *p = nmea + 1;
    while (*p && *p != '*' && *p != '\r' && *p != '\n') {
        crc ^= (uint8_t)*p++;
    }
    if (*p != '*') { return false; }
    int hi = hex_digit(p[1]);
    int lo = hex_digit(p[2]);
    return hi >= 0 && lo >= 0 && crc == (uint8_t)((hi << 4) | lo);
}

/* Split comma-delimited NMEA fields without collapsing empty fields. */
static int nmea_split(char *buf, char *fields[], int max_fields)
{
    int n = 0;
    fields[n++] = buf;
    for (char *p = buf; *p && n < max_fields; ++p) {
        if (*p == ',' || *p == '*') {
            char end = *p;
            *p = '\0';
            fields[n++] = p + 1;
            if (end == '*') { break; }
        }
    }
    return n;
}

bool gnss_parse_gga(const char *nmea, gnss_fix_t *fix)
{
    /* $GxGGA,hhmmss.ss,lat,N,lon,E,q,sats,hdop,alt,M,...*HH */
    if (!nmea || !fix || strncmp(nmea, "$G", 2) != 0 ||
        strstr(nmea, "GGA,") == NULL || !gnss_nmea_checksum_valid(nmea)) {
        return false;
    }
    char tmp[112];
    strncpy(tmp, nmea, sizeof(tmp) - 1);
    tmp[sizeof(tmp) - 1] = '\0';
    char *f[20] = {0};
    int nf = nmea_split(tmp, f, 20);
    if (nf < 10) { return false; }
    int q = atoi(f[6]);
    fix->valid = q > 0 && f[2][0] && f[4][0];
    fix->lat_e7 = nmea_deg(f[2]);
    if (f[3] && (f[3][0] == 'S' || f[3][0] == 's')) { fix->lat_e7 = -fix->lat_e7; }
    fix->lon_e7 = nmea_deg(f[4]);
    if (f[5] && (f[5][0] == 'W' || f[5][0] == 'w')) { fix->lon_e7 = -fix->lon_e7; }
    fix->sats = (uint8_t)atoi(f[7]);
    fix->hdop_x10 = (uint16_t)(strtod(f[8], NULL) * 10.0);
    return true;
}

/* $GNRMC,hhmmss.ss,A,ddmm.mm,N,dddmm.mm,E,...,ddmmyy,...  */
uint32_t gnss_parse_rmc_time(const char *nmea)
{
    if (!nmea) { return 0; }
    const char *p = nmea;
    if (p[0] == '$') { p++; }
    if ((p[0] != 'G' || (p[1] != 'N' && p[1] != 'P')) ||
        p[2] != 'R' || p[3] != 'M' || p[4] != 'C') { return 0; }
    /* field walk without sscanf (hal-host compatible) */
    const char *f[16] = {0};
    unsigned nf = 0;
    f[nf++] = p;
    for (const char *c = p; *c && *c != '*' && nf < 16; c++) {
        if (*c == ',') { f[nf++] = c + 1; }
    }
    if (nf < 10) { return 0; }
    const char *status = f[2];
    if (!status || status[0] != 'A') { return 0; } /* A=active fix */
    const char *tod = f[1];
    const char *dte = f[9];
    if (!tod || !dte) { return 0; }
    unsigned hh = 0, mm = 0, ss = 0, dd = 0, mo = 0, yy = 0;
    if (sscanf(tod, "%2u%2u%2u", &hh, &mm, &ss) < 3) { return 0; }
    if (sscanf(dte, "%2u%2u%2u", &dd, &mo, &yy) < 3) { return 0; }
    if (hh > 23 || mm > 59 || ss > 59 || !dd || dd > 31 || !mo || mo > 12) {
        return 0;
    }
    /* civil->epoch, same arithmetic as rtc core (inlined to avoid deps) */
    /* NMEA carries a two-digit year with no century.  Pivot at 80:
       00-79 -> 2000s, 80-99 -> 1900s.  Correct for every deployment
       this hardware can see (built 2020s); documents the assumption. */
    unsigned y = yy < 80 ? 2000 + yy : 1900 + yy;
    unsigned yr = y - (mo <= 2);
    unsigned era = yr / 400;
    unsigned yoe = yr - era * 400;
    unsigned mp = (mo + 9) % 12;
    unsigned doy = (153 * mp + 2) / 5 + dd - 1;
    unsigned doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
    long days = (long)era * 146097 + (long)doe - 719468;
    if (days < 0) { return 0; }
    return (uint32_t)days * 86400u + hh * 3600u + mm * 60u + ss;
}
