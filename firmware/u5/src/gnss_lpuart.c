// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * GNSS NMEA reader on LPUART1 (PG7=TX AF8, PG8=RX AF8, 9600 8N1).
 * GGA parse is minimal: validity, lat/lon (deg * 1e7), satellite count,
 * HDOP — enough for fix gating and timestamp discipline.
 */

#include "gnss_lpuart.h"

#include <stdlib.h>
#include <string.h>

#if defined(STM32U575xx)
#include "uartx.h"
static u5_uart_t gnss;
#endif

bool gnss_lpuart_init(void)
{
#if defined(STM32U575xx)
    return u5_uart_init(&gnss, LPUART1, 9600,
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

/* ddmm.mmmm -> deg * 1e7 */
static int32_t nmea_deg(const char *f, bool lat)
{
    if (!f || !*f) { return 0; }
    double v = strtod(f, NULL);
    int deg = (int)(v / 100.0);
    double min = v - (double)deg * 100.0;
    double dec = (double)deg + min / 60.0;
    (void)lat;
    return (int32_t)(dec * 1e7 + (v < 0 ? -0.5 : 0.5));
}

bool gnss_parse_gga(const char *nmea, gnss_fix_t *fix)
{
    /* $GxGGA,hhmmss.ss,lat,N,lon,E,q,sats,hdop,alt,M,... */
    if (!nmea || !fix || strncmp(nmea, "$G", 2) != 0 ||
        strstr(nmea, "GGA") == NULL) {
        return false;
    }
    char tmp[96];
    strncpy(tmp, nmea, sizeof(tmp) - 1);
    tmp[sizeof(tmp) - 1] = '\0';
    char *f[16] = {0};
    char *save = NULL;
    int nf = 0;
    for (char *p = strtok_r(tmp, ",", &save); p && nf < 16;
         p = strtok_r(NULL, ",", &save)) {
        f[nf++] = p;
    }
    if (nf < 9) { return false; }
    int q = atoi(f[6]);
    fix->valid = q > 0;
    fix->lat_e7 = nmea_deg(f[2], true);
    if (f[3] && (f[3][0] == 'S' || f[3][0] == 's')) { fix->lat_e7 = -fix->lat_e7; }
    fix->lon_e7 = nmea_deg(f[4], false);
    if (f[5] && (f[5][0] == 'W' || f[5][0] == 'w')) { fix->lon_e7 = -fix->lon_e7; }
    fix->sats = (uint8_t)atoi(f[7]);
    fix->hdop_x10 = (uint16_t)(strtod(f[8], NULL) * 10.0);
    return true;
}
