// SPDX-License-Identifier: AGPL-3.0-or-later
/* Host tests for wire-v3 records, chunking, guano, audio policy, scheduler,
 * PPS discipline, and RTC conversion logic. */
#include "v3_telemetry2.h"
#include "v3_chunk.h"
#include "guano.h"
#include "audio_policy.h"
#include "sched_core.h"
#include "pps_core.h"
#include "rtc_rx8900.h"
#include "wav.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

static void telemetry2_tests(void)
{
    v3_gnss_record_t g = {
        .time = { .sequence = 7, .uptime_ms = 1000, .epoch_s = 1750000000,
                  .epoch_ms = 250, .clock_source = V3_CLOCK_GNSS_PPS },
        .lat_e7 = 332345678, .lon_e7 = -1156789012, .sats = 9,
        .hdop_x10 = 12, .fix_valid = 1,
    };
    uint8_t buf[64];
    size_t n = 0;
    assert(v3_gnss_encode(&g, buf, sizeof buf, &n) && n == V3_TLM_GNSS_SIZE);
    v3_gnss_record_t back;
    assert(v3_gnss_decode(buf, n, &back));
    assert(back.lat_e7 == g.lat_e7 && back.lon_e7 == g.lon_e7);
    assert(back.time.epoch_s == g.time.epoch_s && back.time.epoch_ms == 250);
    /* uptime-only clock must not carry epoch */
    v3_epoch_t bad = { .sequence = 1, .epoch_s = 100, .clock_source = V3_CLOCK_UPTIME };
    assert(!v3_epoch_valid(&bad));
    /* rtc clock must carry epoch */
    bad.clock_source = V3_CLOCK_RTC;
    bad.epoch_s = 0;
    assert(!v3_epoch_valid(&bad));
    /* reject corrupt decode */
    buf[0] = 1; /* wrong version */
    assert(!v3_gnss_decode(buf, n, &back));

    v3_health_record_t h = {
        .time = { .sequence = 2, .uptime_ms = 5, .epoch_s = 1750000001,
                  .clock_source = V3_CLOCK_GNSS_NMEA },
        .vbat_mv = 3900, .sd_free_kb = 7000000, .fault_count = 0,
        .temp_c100 = 2312, .clock_source = V3_CLOCK_GNSS_NMEA, .uptime_days = 3,
    };
    assert(v3_health_encode(&h, buf, sizeof buf, &n));
    v3_health_record_t hb;
    assert(v3_health_decode(buf, n, &hb) && hb.vbat_mv == 3900);

    v3_trig_record_t tr = {
        .time = { .sequence = 3, .epoch_s = 1750000002, .clock_source = V3_CLOCK_RTC },
        .source = V3_TRIG_PIR, .detail = 1,
    };
    assert(v3_trig_encode(&tr, buf, sizeof buf, &n));
    tr.source = 99;
    assert(!v3_trig_encode(&tr, buf, sizeof buf, &n));

    v3_deploy_record_t dp = {
        .time = { .sequence = 4, .epoch_s = 1750000003, .clock_source = V3_CLOCK_GNSS_NMEA },
        .opening = 1, .lat_e7 = 332345678, .lon_e7 = -1156789012,
        .consent_scope = 1, .node_id = "ecocell-test-0001",
    };
    assert(v3_deploy_encode(&dp, buf, sizeof buf, &n));
    v3_deploy_record_t dpb;
    assert(v3_deploy_decode(buf, n, &dpb));
    assert(memcmp(dpb.node_id, "ecocell-test-0001", 17) == 0);
}

static void chunk_tests(void)
{
    uint8_t object[1000];
    for (int i = 0; i < 1000; i++) { object[i] = (uint8_t)i; }
    uint8_t frame[256];
    uint8_t dst[1000] = {0};
    v3_chunk_rx_t rx;
    v3_chunk_rx_reset(&rx);
    /* 1000 bytes in 5 chunks of 200 */
    int result = 0;
    for (uint16_t seq = 0; seq < 5 && result == 0; seq++) {
        size_t len = v3_chunk_encode(frame, sizeof frame, 42, seq, 5, 1000,
                                     object + seq * 200, 200);
        assert(len == 200 + V3_CHUNK_HDR);
        result = v3_chunk_rx_feed(&rx, frame, len, dst, sizeof dst);
    }
    assert(result == 1);
    assert(memcmp(dst, object, 1000) == 0);
    /* mid-object join is dropped */
    v3_chunk_rx_reset(&rx);
    size_t len = v3_chunk_encode(frame, sizeof frame, 42, 2, 5, 1000, object, 200);
    assert(v3_chunk_rx_feed(&rx, frame, len, dst, sizeof dst) == -1);
    assert(!rx.active);
    /* sequence violation resets */
    v3_chunk_rx_reset(&rx);
    len = v3_chunk_encode(frame, sizeof frame, 42, 0, 5, 1000, object, 200);
    assert(v3_chunk_rx_feed(&rx, frame, len, dst, sizeof dst) == 0);
    len = v3_chunk_encode(frame, sizeof frame, 42, 2, 5, 1000, object, 200);
    assert(v3_chunk_rx_feed(&rx, frame, len, dst, sizeof dst) == -1);
    /* oversize object rejected */
    len = v3_chunk_encode(frame, sizeof frame, 42, 0, 5, 2000000, object, 10);
    assert(len == 0);
}

static void guano_tests(void)
{
    guano_meta_t m = {
        .node_id = "ecocell-test-0001", .make = "living-resources",
        .model = "EcoCell v3.2", .firmware = "u5-test",
        .epoch_s = 1750000000, .epoch_ms = 0,
        .lat_e7 = 332345678, .lon_e7 = -1156789012,
        .temp_c100 = 2312, .gain_x10 = 10, .sample_rate = 48000,
        .clock_source = 3,
    };
    char out[1024];
    size_t n = guano_write(&m, out, sizeof out);
    assert(n > 100);
    assert(strstr(out, "GUANO|Version: 1.0"));
    assert(strstr(out, "Timestamp: 2025-06-15"));
    assert(strstr(out, "Samplerate: 48000"));
    assert(strstr(out, "Loc Position: 33.2345678 -115.6789012"));
    assert(strstr(out, "Temperature Ext: 23.12"));
    assert(strstr(out, "EcoCell|Clock Source: 3"));
    /* invalid inputs rejected */
    m.sample_rate = 0;
    assert(guano_write(&m, out, sizeof out) == 0);
}

static void audio_policy_tests(void)
{
    audio_policy_t p = audio_policy_defaults();
    /* science default: 1 min on within every 5-min cycle outside bio windows */
    assert(audio_should_record(&p, 720, 720 * 60));      /* noon, cycle start */
    assert(audio_should_record(&p, 720, 720 * 60 + 59));
    assert(!audio_should_record(&p, 720, 720 * 60 + 60)); /* off phase */
    assert(!audio_should_record(&p, 720, 720 * 60 + 299));
    assert(audio_should_record(&p, 720, 720 * 60 + 300)); /* next cycle */
    /* bio window default dawn 04:30-10:00 = 270..600 */
    assert(audio_in_bio_window(&p, 300));
    assert(!audio_in_bio_window(&p, 720));
    /* continuous mode always records */
    p.mode = AUDIO_MODE_CONTINUOUS;
    assert(audio_should_record(&p, 720, 720 * 60 + 200));
    /* off never records */
    p.mode = AUDIO_MODE_OFF;
    assert(!audio_should_record(&p, 300, 300 * 60));
    /* activity trigger */
    p = audio_policy_defaults();
    assert(audio_activity_triggered(&p, 300));
    assert(!audio_activity_triggered(&p, 299));
    p.activity_trigger_enabled = false;
    assert(!audio_activity_triggered(&p, 1000));
}

static void sched_tests(void)
{
    sched_windows_t w = { .env_next_s = 100, .audio_next_s = 50,
                          .health_next_s = UINT32_MAX,
                          .gnss_next_s = UINT32_MAX };
    bool wraps = false;
    assert(sched_next_wake(&w, 10, &wraps) == 50 && !wraps);
    /* advance past-scheduled windows */
    assert(sched_advance(100, 250, 60) == 280);
    assert(sched_advance(0, 0, 1) == 1);
    assert(sched_advance(5, 5, 5) == 10);
    (void)wraps;
}

static void pps_tests(void)
{
    pps_discipline_t d = { .tick_hz = 1000000 };
    pps_update(&d, 1000000, 1750000000);
    assert(d.synced);
    uint32_t es;
    uint16_t ems;
    /* 1.5s later: epoch +1s, 500ms part */
    assert(pps_to_epoch(&d, 2500000, &es, &ems));
    assert(es == 1750000001 && ems == 500);
    /* drift estimation: after 100s the timer gained 1ms => +10000 ppb */
    for (int i = 1; i <= 10; i++) {
        pps_update(&d, 2500000 + (uint32_t)i * 1001000,
                   1750000001 + (uint32_t)i * 10);
    }
    assert(d.drift_ppb != 0);
    /* unsynced conversion fails */
    pps_discipline_t empty = { .tick_hz = 1000000 };
    assert(!pps_to_epoch(&empty, 5, &es, &ems));
}

static void rtc_tests(void)
{
    assert(rtc_bcd_encode(59) == 0x59);
    assert(rtc_bcd_decode(0x59) == 59);
    assert(rtc_bcd_decode(0xFF) == 0xFF);
    rtc_time_t t = { .year = 2026, .month = 2, .day = 29, .hour = 23,
                     .minute = 59, .second = 59 };
    assert(!rtc_time_valid(&t)); /* 2026 not a leap year */
    t.year = 2024;
    assert(rtc_time_valid(&t));
    uint8_t regs[7];
    assert(rtc_regs_encode(&t, regs));
    rtc_time_t back;
    assert(rtc_regs_decode(regs, &back));
    assert(back.year == 2024 && back.month == 2 && back.day == 29);
    /* epoch round-trip */
    uint32_t epoch = rtc_time_to_epoch(&t);
    assert(epoch > 1700000000u);
    rtc_time_t rt;
    assert(rtc_epoch_to_time(epoch, &rt));
    assert(rt.year == 2024 && rt.month == 2 && rt.day == 29 &&
           rt.hour == 23 && rt.minute == 59 && rt.second == 59);
    /* known epoch: 1970-01-01 00:00:00 = 0 */
    rtc_time_t epoch0 = { .year = 1970, .month = 1, .day = 1 };
    /* note: year 1970 < 2000 validity floor — verify boundary instead */
    assert(!rtc_time_valid(&epoch0));
    rtc_time_t y2k = { .year = 2000, .month = 1, .day = 1 };
    assert(rtc_time_to_epoch(&y2k) == 946684800u);
}


static void wav_tests(void)
{
    wav_fmt_t fmt = { .sample_rate = 48000, .channels = 1, .bits_per_sample = 16 };
    uint8_t hdr[WAV_HEADER_BYTES];
    assert(wav_header_encode(hdr, &fmt, 0));
    assert(wav_header_valid(hdr));
    wav_finalize_patch(hdr, 96000);
    assert(wav_header_valid(hdr));
    uint32_t riff = (uint32_t)hdr[4] | ((uint32_t)hdr[5] << 8) |
                    ((uint32_t)hdr[6] << 16) | ((uint32_t)hdr[7] << 24);
    assert(riff == 36u + 96000u);
    /* reject bad format parameters */
    fmt.sample_rate = 0;
    assert(!wav_header_encode(hdr, &fmt, 0));
    fmt.sample_rate = 48000;
    fmt.channels = 4;
    assert(!wav_header_encode(hdr, &fmt, 0));
    /* guan chunk: odd body gets pad byte, correct size field */
    uint8_t chunk[256];
    size_t n = wav_guano_chunk_encode(chunk, sizeof chunk, "abc", 3);
    assert(n == 8 + 3 + 1);
    assert(chunk[0] == 'g' && chunk[1] == 'u' && chunk[2] == 'a' && chunk[3] == 'n');
    assert((uint32_t)chunk[4] == 3u);
    n = wav_guano_chunk_encode(chunk, sizeof chunk, "abcd", 4);
    assert(n == 8 + 4);
    assert(wav_guano_chunk_encode(chunk, 4, "abcd", 4) == 0);
}


/* --- sd capacity victim picking --- */
#include "../../../firmware/u5/src/sd_capacity.h"

static void test_sd_capacity(void)
{
    /* three day-dirs, 500 MB free, 2 GB watermark: oldest days die first */
    uint32_t day_kb[3] = {900000u, 900000u, 900000u};
    uint8_t victims[3] = {0xff, 0xff, 0xff};
    uint8_t n = sd_capacity_pick_victims(500000u, 2097152u, day_kb, 3,
                                         victims, 3);
    assert(n == 2);   /* 0.5 + 0.9 + 0.9 = 2.3 GB >= watermark */
    assert(victims[0] == 0 && victims[1] == 1);
    /* already sufficient: nothing deleted */
    n = sd_capacity_pick_victims(3000000u, 2097152u, day_kb, 3, victims, 3);
    assert(n == 0);
    /* max_victims bound respected */
    n = sd_capacity_pick_victims(0u, 2097152u, day_kb, 3, victims, 1);
    assert(n == 1);
    /* NULL safety */
    assert(sd_capacity_pick_victims(0u, 100u, NULL, 3, victims, 3) == 0);
    printf("sd capacity tests passed\n");
}

int main(void)
{
    test_sd_capacity();
    telemetry2_tests();
    chunk_tests();
    guano_tests();
    audio_policy_tests();
    sched_tests();
    pps_tests();
    rtc_tests();
    wav_tests();
    puts("v3 phase-2 host tests passed");
    return 0;
}
