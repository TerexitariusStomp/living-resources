// SPDX-License-Identifier: AGPL-3.0-or-later
#include "env_i2c.h"
#include "gnss_lpuart.h"
#include "rak_uart.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>


static void rmc_time_tests(void)
{
    /* $GNRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A
       classic example: 23 March 1994 12:35:19 UTC */
    uint32_t epoch = gnss_parse_rmc_time(
        "$GNRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A");
    /* 1994-03-23 12:35:19 UTC = 764426119 */
    assert(epoch == 764426119u);
    /* void status rejected */
    assert(gnss_parse_rmc_time(
        "$GNRMC,123519,V,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W") == 0);
    /* garbage rejected */
    assert(gnss_parse_rmc_time("hello") == 0);
    assert(gnss_parse_rmc_time(NULL) == 0);
    /* modern date: 2025-06-15 08:00:00 UTC = 1749974400 */
    epoch = gnss_parse_rmc_time(
        "$GNRMC,080000,A,3314.0741,N,11540.7341,W,0.1,0.0,150625,,,A");
    assert(epoch == 1749974400u);
}

int main(void)
{
    rmc_time_tests();
    const uint8_t sample_a[2] = {0xBE, 0xEF};
    const uint8_t sample_b[2] = {0x66, 0x66};
    assert(sht40_crc8(sample_a) == 0x92);
    assert(sht40_crc8(sample_b) == 0x93);

    assert(hp203b_decode20(0x00, 0x0A, 0x5C) == 2652);
    assert(hp203b_decode20(0xFF, 0xFC, 0x02) == -1022);
    assert(hp203b_decode20(0x01, 0x8A, 0x9E) == 101022);

    assert(bh1730_lux_x10(1200, 180) == 10560);
    assert(bh1730_lux_x10(0, 0) == 0);
    assert(bh1730_lux_x10(100, 300) == 0);

    assert(rak_dts_params_valid(903000000, 8, 500, 21));
    assert(rak_dts_params_valid(914200000, 8, 500, 5));
    assert(!rak_dts_params_valid(903800000, 8, 500, 14));
    assert(!rak_dts_params_valid(904600000, 7, 500, 14));
    assert(!rak_dts_params_valid(904600000, 8, 125, 14));
    assert(!rak_dts_params_valid(904600000, 8, 500, 22));

    const char *gga =
        "$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47";
    gnss_fix_t fix = {0};
    assert(gnss_nmea_checksum_valid(gga));
    assert(gnss_parse_gga(gga, &fix));
    assert(fix.valid);
    assert(fix.lat_e7 == 481173000);
    assert(fix.lon_e7 == 115166667);
    assert(fix.sats == 8);
    assert(fix.hdop_x10 == 9);
    assert(!gnss_parse_gga(
        "$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*46",
        &fix));
    const char *no_fix = "$GPGGA,,,,,,0,00,99.99,,,,,,*48";
    memset(&fix, 0, sizeof(fix));
    assert(gnss_parse_gga(no_fix, &fix));
    assert(!fix.valid);
    puts("U5 sensor/GNSS conversion tests passed");
    return 0;
}
