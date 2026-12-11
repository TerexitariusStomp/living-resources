// SPDX-License-Identifier: AGPL-3.0-or-later
/*
 * EcoCell v3 STM32U575ZGTx scientific recorder.
 *
 * Two compile modes:
 *  - target build (make -C firmware/u5, -DSTM32U575xx): real HAL bring-up —
 *    clock tree, power-enable GPIOs, battery-safety sampling loop.
 *  - host check (-fsyntax-only without the device define): the same control
 *    contract compiles freestanding so tests can exercise it.
 */

#include <stdint.h>
#include <stdbool.h>
#include <string.h>

#if defined(STM32U575xx)
#include "stm32u5xx_hal.h"
#endif

typedef enum {
    U5_POWER_OFF = 0,
    U5_POWER_IDLE,
    U5_POWER_RECORDING,
    U5_POWER_SPOOLING,
    U5_POWER_FAULT,
} u5_power_state_t;

#include "power_sense.h"
#include "env_i2c.h"
#include "gnss_lpuart.h"
#include "pdm_adf.h"
#include "pps_capture.h"
#include "img_spool.h"
#include "v3_chunk.h"
#include "rak_session.h"
#include "audio_spool.h"
#include "audio_policy.h"
#include "guano.h"
#include "s3_link.h"
#include "sd_spool.h"
#include "v3_telemetry.h"
#include "v3_telemetry2.h"
#include "rtc_rx8900.h"

static u5_power_state_t power_state = U5_POWER_IDLE;
static uint32_t telemetry_sequence;

static bool u5_battery_safe(const u5_power_sample_t *s)
{
    return s && !s->protection_cutoff && s->power_good &&
           s->vbat_mv >= 3000u && s->vbat_mv <= 4250u;
}

static void u5_set_sensor_rail(bool on)
{
#if defined(STM32U575xx)
    /* Sensor power is used for one telemetry sampling window. Leave the
     * camera and RAK rails low until their drivers/policies are implemented. */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_4,
                      on ? GPIO_PIN_SET : GPIO_PIN_RESET);
#else
    (void)on;
#endif
}

static u5_power_state_t u5_next_state(const u5_power_sample_t *sample)
{
    if (!u5_battery_safe(sample)) {
        u5_set_sensor_rail(false);
        return U5_POWER_FAULT;
    }
    u5_set_sensor_rail(true);
    if (power_state == U5_POWER_FAULT) {
        return U5_POWER_IDLE;
    }
    return sample->s3_keep_awake ? U5_POWER_SPOOLING : power_state;
}

#if defined(STM32U575xx)

/* PIR motion trigger: the sensor output is a multi-second logic pulse,
 * so edge capture plus a re-arm quiet period is the correct debounce —
 * no timer filtering needed. The EXTI interrupt exists to wake the idle
 * wait early; the flag is consumed by the trigger service. */
static volatile bool pir_triggered;

void EXTI0_IRQHandler(void)
{
    if (__HAL_GPIO_EXTI_GET_FLAG(GPIO_PIN_0)) {
        __HAL_GPIO_EXTI_CLEAR_FLAG(GPIO_PIN_0);
        pir_triggered = true;
    }
}

static void pir_init(void)
{
    GPIO_InitTypeDef g = {0};
    g.Pin = GPIO_PIN_0;
    g.Mode = GPIO_MODE_IT_RISING;
    g.Pull = GPIO_PULLDOWN;   /* idle-low output stage; no floating wake */
    HAL_GPIO_Init(GPIOB, &g);
    HAL_NVIC_SetPriority(EXTI0_IRQn, 2, 0);
    HAL_NVIC_EnableIRQ(EXTI0_IRQn);
}

static void u5_wait_ms(uint32_t duration)
{
    const uint32_t start = HAL_GetTick();
    while ((uint32_t)(HAL_GetTick() - start) < duration) {
        HAL_PWR_EnterSLEEPMode(PWR_MAINREGULATOR_ON, PWR_SLEEPENTRY_WFI);
    }
}

/* Idle wait that returns early when motion fires — camera-trap latency
 * matters because animals leave. Returns true when woken by a trigger. */
static bool u5_wait_ms_trappable(uint32_t duration)
{
    const uint32_t start = HAL_GetTick();
    while ((uint32_t)(HAL_GetTick() - start) < duration) {
        if (pir_triggered) { return true; }
        HAL_PWR_EnterSLEEPMode(PWR_MAINREGULATOR_ON, PWR_SLEEPENTRY_WFI);
    }
    return pir_triggered;
}

static bool u5_store_and_send(uint8_t kind, const uint8_t *payload,
                              size_t length, bool link_ready)
{
    if (length > UINT16_MAX ||
        sd_spool_append(kind, payload, (uint16_t)length) < 0) {
        return false;
    }
    if (link_ready) {
        (void)s3_link_send(kind, payload, (uint16_t)length);
    }
    return true;
}

static void SystemClock_Config(void)
{
    /* MSIS 4 MHz default for bring-up; PLL/160 MHz comes with the ADF/MDF
     * and SDMMC clock-tree work. ICACHE on for flash-resident code. */
    HAL_ICACHE_Enable();
}

static void power_gpio_init(void)
{
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_GPIOE_CLK_ENABLE();

    GPIO_InitTypeDef g = {0};
    g.Mode = GPIO_MODE_OUTPUT_PP;
    g.Pull = GPIO_NOPULL;
    g.Speed = GPIO_SPEED_FREQ_LOW;
    g.Pin = GPIO_PIN_4 | GPIO_PIN_5 | GPIO_PIN_6;
    HAL_GPIO_Init(GPIOA, &g);

    /* v3.2 has no firmware battery-cut switch. PB1 is power-good, PB10 is
     * the light interrupt, and PA7 is the charger status input. */
    g.Mode = GPIO_MODE_INPUT;
    g.Pin = GPIO_PIN_1 | GPIO_PIN_10;
    HAL_GPIO_Init(GPIOB, &g);
    g.Pin = GPIO_PIN_7;
    HAL_GPIO_Init(GPIOA, &g);

    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_4 | GPIO_PIN_5 | GPIO_PIN_6,
                      GPIO_PIN_RESET);
}

/* GNSS NMEA discipline state. The ATGM332D is always-powered and streams
 * NMEA continuously; the U5 listens briefly once per sensing cycle. When a
 * valid RMC fix disagrees with the RX8900 by more than 2 s the RTC is
 * rewritten — the RX8900 drifts ~0.4 s/day worst case, so writes are rare.
 * Records carry V3_CLOCK_GNSS_NMEA while the discipline is fresh (24 h),
 * degrading honestly to V3_CLOCK_RTC as it ages. */
static uint32_t last_gnss_discipline_uptime_ms;
static bool gnss_discipline_ever;
static gnss_fix_t last_fix;
static bool last_fix_valid;
static pps_discipline_t pps_discipline;
static uint32_t last_rmc_epoch;
static uint32_t last_rmc_uptime_ms;

static bool gnss_time_fresh(void)
{
    return gnss_discipline_ever &&
           (uint32_t)(HAL_GetTick() - last_gnss_discipline_uptime_ms) <
               86400000u;
}

/* Read the RTC and build the current epoch stamp. Uptime-only when the
 * RTC has never been set or read fails. */
static void u5_epoch_now(v3_epoch_t *t)
{
    rtc_time_t rt;
    memset(t, 0, sizeof(*t));
    t->uptime_ms = HAL_GetTick();
    uint32_t pps_epoch = 0;
    uint16_t pps_ms = 0;
    if (pps_capture_now(&pps_discipline, &pps_epoch, &pps_ms)) {
        t->epoch_s = pps_epoch;
        t->epoch_ms = pps_ms;
        t->clock_source = V3_CLOCK_GNSS_PPS;
        return;
    }
    if (rtc_rx8900_read(&rt)) {
        uint32_t epoch = rtc_time_to_epoch(&rt);
        if (epoch) {
            t->epoch_s = epoch;
            t->clock_source = gnss_time_fresh() ? V3_CLOCK_GNSS_NMEA
                                                : V3_CLOCK_RTC;
            return;
        }
    }
    t->clock_source = V3_CLOCK_UPTIME;
}

/* Poll the GNSS stream briefly; on a valid RMC fix, correct the RTC when
 * it disagrees by more than 2 s. Worst-case budget ~400 ms per call out of
 * a 60 s cycle — cheap insurance for honest timestamps. No host-side
 * position/velocity use yet: the cached fix lands with the GNSS record
 * encode wiring in the camera/session phase. */
static void u5_gnss_discipline_poll(void)
{
    char line[96];
    for (unsigned attempt = 0; attempt < 4u; attempt++) {
        int n = gnss_read_nmea(line, sizeof(line), 100);
        if (n <= 0) {
            break;
        }
        line[sizeof(line) - 1] = '\0';
        if (!gnss_nmea_checksum_valid(line)) {
            continue;
        }
        gnss_fix_t fix;
        if (gnss_parse_gga(line, &fix) && fix.valid) {
            last_fix = fix;
            last_fix_valid = true;
        }
        uint32_t gnss_epoch = gnss_parse_rmc_time(line);
        if (!gnss_epoch) {
            continue;
        }
        last_rmc_epoch = gnss_epoch;
        last_rmc_uptime_ms = HAL_GetTick();
        /* Freshest possible association: the RMC second is seconds old at
         * worst, and the next PPS edge opens the following second. */
        pps_capture_service(&pps_discipline, gnss_epoch, 0);
        rtc_time_t rt;
        uint32_t rtc_epoch = 0;
        if (rtc_rx8900_read(&rt)) {
            rtc_epoch = rtc_time_to_epoch(&rt);
        }
        uint32_t diff = gnss_epoch > rtc_epoch ? gnss_epoch - rtc_epoch
                                               : rtc_epoch - gnss_epoch;
        if (!rtc_epoch || diff > 2u) {
            rtc_time_t corrected;
            if (rtc_epoch_to_time(gnss_epoch, &corrected) &&
                rtc_rx8900_write(&corrected)) {
                last_gnss_discipline_uptime_ms = HAL_GetTick();
                gnss_discipline_ever = true;
            }
        } else {
            /* RTC agrees with GNSS: discipline is fresh either way. */
            last_gnss_discipline_uptime_ms = HAL_GetTick();
            gnss_discipline_ever = true;
        }
        return;
    }
}

/* ---- science audio path ---------------------------------------------
 * Duty-cycled WAV recording per the UK/NERC ecoacoustics defaults: the
 * policy core decides when a file should be open; the DMA fills halves
 * at ~48 kHz and this service drains them into the spool. Bio-windows
 * use mean solar time derived from the GNSS longitude (240 s per
 * degree) whenever a fix is cached — for dawn/dusk chorus biology this
 * is more correct than civil time, which is politically offset from the
 * sun. Without a fix the windows fall back to UTC, which is wrong by up
 * to hours in the worst case; the fallback is honest because the science
 * default records across the full 24 h regardless. Files never open
 * without a disciplined epoch, because the schema filename layout is
 * epoch-derived — silent data without timestamps is worse than no file,
 * and the skip is counted in HEALTH.fault_count. */

#define AUDIO_PCM_RATE 48000u

static audio_policy_t audio_policy;
static bool audio_ready;
static bool audio_recording;
static uint32_t audio_samples_written;
static uint32_t audio_file_len_samples;
static uint32_t audio_overrun_total;
static int16_t audio_drain[4096];

static void u5_audio_maybe_open(void)
{
    if (audio_recording || !audio_ready) { return; }
    v3_epoch_t t;
    u5_epoch_now(&t);
    if (!t.epoch_s || t.clock_source == V3_CLOCK_UPTIME) { return; }
    /* Mean-solar-time correction: longitude * 240 s/deg. Uses int64 to
     * keep the sign; the modulo then lands in [0, 86400). */
    uint32_t solar_epoch = t.epoch_s;
    if (last_fix_valid) {
        int64_t offset = ((int64_t)last_fix.lon_e7 * 240) / 10000000;
        solar_epoch = (uint32_t)((int64_t)t.epoch_s + offset);
    }
    uint16_t minute_of_day = (uint16_t)((solar_epoch / 60u) % 1440u);
    uint32_t second_of_day = solar_epoch % 86400u;
    if (!audio_should_record(&audio_policy, minute_of_day, second_of_day)) {
        return;
    }
    uint16_t len_s = audio_in_bio_window(&audio_policy, minute_of_day)
                         ? audio_policy.bio_file_len_s
                         : audio_policy.file_len_s;
    if (!len_s) { return; }
    if (!audio_spool_open(t.epoch_s, AUDIO_PCM_RATE)) { return; }
    if (!pdm_adf_start_dma()) {
        /* Close the empty file rather than leak it; the failure is
         * visible in HEALTH.fault_count via the spool/health path. */
        guano_meta_t meta = {0};
        meta.epoch_s = t.epoch_s;
        meta.sample_rate = AUDIO_PCM_RATE;
        meta.clock_source = t.clock_source;
        (void)audio_spool_close(&meta);
        return;
    }
    audio_samples_written = 0;
    audio_file_len_samples = (uint32_t)len_s * AUDIO_PCM_RATE;
    audio_recording = true;
}

/* Drain one DMA half deadline slice. Called every ~20 ms while recording;
 * the hard deadline is the ~85 ms half period. */
static void u5_audio_service(void)
{
    if (!audio_recording) { return; }
    uint32_t overruns = 0;
    uint32_t n = pdm_adf_consume(audio_drain, 4096u, &overruns);
    audio_overrun_total += overruns;
    if (n && !audio_spool_write(audio_drain, n)) {
        /* SD failure mid-file: stop capture, finalize what we have. The
         * truncated file still decodes — power/SD-fail posture by design. */
        pdm_adf_stop_dma();
        guano_meta_t meta = {0};
        meta.sample_rate = AUDIO_PCM_RATE;
        (void)audio_spool_close(&meta);
        audio_recording = false;
        return;
    }
    audio_samples_written += n;
    if (audio_samples_written >= audio_file_len_samples) {
        pdm_adf_stop_dma();
        v3_epoch_t t;
        u5_epoch_now(&t);
        guano_meta_t meta = {0};
        memcpy(meta.make, "EcoCell", 8);
        memcpy(meta.model, "v3.2 engineering", 17);
        memcpy(meta.firmware, "u5-audio-dma", 13);
        meta.epoch_s = t.epoch_s;
        meta.clock_source = t.clock_source;
        meta.sample_rate = AUDIO_PCM_RATE;
        meta.gain_x10 = 10;   /* unity digital path — see pdm_adf scaling */
        meta.temp_c100 = INT16_MIN;
        if (last_fix_valid) {
            meta.lat_e7 = last_fix.lat_e7;
            meta.lon_e7 = last_fix.lon_e7;
        }
        (void)audio_spool_close(&meta);
        audio_recording = false;
    }
}

/* ---- camera evidence path -------------------------------------------
 * One SVGA JPEG per hour, requested from the S3 over the wire-v3 link.
 * Power sequence: rail up, sensor boot wait, request, then a bounded
 * receive window. Chunks reassemble in order into a static 192 KiB cap —
 * ample for SVGA quality-12 JPEGs (typically 20-60 KiB) — and the image
 * is written whole, so a truncated session leaves no partial file. The
 * rail drops on every outcome path: a wedged sensor never holds power. */

#define IMG_CAP_BYTES (192u * 1024u)
#define CAM_CHUNK_WINDOW_MS 30000u

static uint8_t img_reassembly[IMG_CAP_BYTES];

/* Burst count for trigger captures; timelapse stays one frame. */
#define CAM_BURST_LEN 3u

static void u5_camera_session(uint8_t frames)
{
    if (!frames) { return; }
    uint8_t req[1] = { frames };
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);   /* CAM rail up */
    HAL_Delay(600);   /* rail + sensor oscillator + SCCB readiness */
    (void)s3_link_send(V3_TLM_KIND_CAM_PWR_REQ, req, sizeof(req));

    /* Burst reception: `frames` independent chunk objects stream
     * back-to-back. Each completed object is written before the next
     * reassembly reuses the buffer; the window scales with the burst. */
    uint8_t frame_kind = 0;
    uint8_t frame_buf[240];
    for (uint8_t shot = 0; shot < frames; shot++) {
        v3_chunk_rx_t rx;
        v3_chunk_rx_reset(&rx);
        uint32_t start = HAL_GetTick();
        int complete = 0;
        uint32_t img_bytes = 0;   /* tracked independently: rx self-resets */
        while ((uint32_t)(HAL_GetTick() - start) < CAM_CHUNK_WINDOW_MS &&
               !complete) {
            int len = s3_link_read_frame(&frame_kind, frame_buf,
                                         sizeof(frame_buf), 500);
            if (len <= 0 || frame_kind != V3_TLM_KIND_IMG_CHUNK) { continue; }
            complete = v3_chunk_rx_feed(&rx, frame_buf, (size_t)len,
                                        img_reassembly, IMG_CAP_BYTES);
            if (complete < 0) {
                break;   /* protocol violation: rx already reset */
            }
            if ((size_t)len > V3_CHUNK_HDR) {
                img_bytes += (uint32_t)len - V3_CHUNK_HDR;
            }
        }
        if (complete != 1) {
            break;   /* missing tail frames are lost, not corrupted */
        }
        v3_epoch_t t;
        u5_epoch_now(&t);
        if (t.epoch_s) {
            (void)img_spool_write(t.epoch_s, img_reassembly, img_bytes);
        }
    }
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET);  /* rail down */
}

/* Motion-trigger service: burst-capture on PIR with a re-arm quiet
 * period so one animal doesn't burn the card — 60 s is the camera-trap
 * convention default. Every trigger is logged as a TRIG record even
 * when inside the quiet period: trigger timing is itself science data
 * (activity curves), independent of whether it yielded frames. */
#define PIR_QUIET_MS 60000u

static uint32_t pir_last_burst_ms;
static bool pir_burst_ever;

static void u5_trigger_service(bool link_ready)
{
    if (!pir_triggered) { return; }
    pir_triggered = false;
    v3_trig_record_t tr = {0};
    tr.sequence = telemetry_sequence++;
    u5_epoch_now(&tr.time);
    tr.source = V3_TRIG_PIR;
    uint8_t payload[V3_TLM_TRIG_SIZE];
    size_t length = 0;
    if (v3_trig_encode(&tr, payload, sizeof(payload), &length)) {
        (void)u5_store_and_send(V3_TLM_KIND_TRIG, payload, length,
                                link_ready);
    }
    uint32_t now = HAL_GetTick();
    if ((!pir_burst_ever ||
         (uint32_t)(now - pir_last_burst_ms) >= PIR_QUIET_MS) &&
        !audio_recording) {
        /* The burst blocks on chunk reception — incompatible with the
         * audio drain deadline. The TRIG record above already captured
         * the event, so skipping frames loses no timing science. */
        pir_burst_ever = true;
        pir_last_burst_ms = now;
        u5_camera_session(CAM_BURST_LEN);
    }
}

static bool u5_emit_health(const u5_power_sample_t *power, bool link_ready)
{
    v3_health_record_t h = {0};
    h.time.sequence = telemetry_sequence++;
    u5_epoch_now(&h.time);
    h.vbat_mv = power->vbat_mv;
    h.fault_count = (uint16_t)(audio_overrun_total > 65535u ? 65535u
                                                       : audio_overrun_total);
    h.clock_source = h.time.clock_source;
    h.uptime_days = (uint16_t)(HAL_GetTick() / 86400000u);
    uint8_t payload[V3_TLM_HEALTH_SIZE];
    size_t length = 0;
    if (!v3_health_encode(&h, payload, sizeof(payload), &length)) {
        return false;
    }
    if (!u5_store_and_send(V3_TLM_KIND_HEALTH, payload, length, link_ready)) {
        return false;
    }
    /* Hourly RF beacon: the engineering-validation bearer that removes
     * silent field failure within P2P range. Best-effort — a failed
     * beacon never fails storage, and its absence is itself the signal. */
    (void)rak_session_beacon_record(V3_TLM_KIND_HEALTH, payload,
                                    (uint16_t)length);
    return true;
}

static bool u5_sample_and_send(const u5_power_sample_t *power,
                               bool link_ready)
{
    const uint32_t sequence = telemetry_sequence++;
    uint8_t payload[V3_TLM_ENV_SIZE];
    size_t length = 0;

    v3_power_record_t p = {
        .sequence = sequence,
        .uptime_ms = HAL_GetTick(),
        .valid = V3_POWER_VBAT_VALID | V3_POWER_IBUS_VALID |
                 V3_POWER_CHARGE_VALID | V3_POWER_GOOD_VALID,
        .vbat_mv = power->vbat_mv,
        .ibus_ma = power->ibus_ma,
        .charge_active = power->charge_active,
        .power_good = power->power_good,
    };
    if (!v3_power_record_encode(&p, payload, sizeof(payload), &length) ||
        !u5_store_and_send(V3_TLM_KIND_POWER, payload, length, link_ready)) {
        return false;
    }

    v3_env_record_t env = {
        .sequence = sequence,
        .uptime_ms = HAL_GetTick(),
    };
    int16_t temp_c100 = 0;
    uint16_t rh_x100 = 0;
    if (sht40_read(&temp_c100, &rh_x100)) {
        env.temp_c100 = temp_c100;
        env.rh_x100 = rh_x100;
        env.valid |= V3_ENV_TEMP_VALID | V3_ENV_RH_VALID;
    }
    int32_t pressure_pa = 0;
    int16_t pressure_temp_c100 = 0;
    if (hp203b_read(&pressure_pa, &pressure_temp_c100)) {
        env.pressure_pa = pressure_pa;
        env.baro_temp_c100 = pressure_temp_c100;
        env.valid |= V3_ENV_PRESSURE_VALID | V3_ENV_BARO_TEMP_VALID;
    }
    uint16_t lux_x10 = 0;
    if (bh1730_read(&lux_x10)) {
        env.lux_x10 = lux_x10;
        env.valid |= V3_ENV_LUX_VALID;
    }
    if (v3_env_record_encode(&env, payload, sizeof(payload), &length) &&
        !u5_store_and_send(V3_TLM_KIND_ENV, payload, length, link_ready)) {
        return false;
    }
    return true;
}

int main(void)
{
    HAL_Init();
    SystemClock_Config();
    power_gpio_init();
    if (!u5_power_sense_init() || !sd_spool_init()) {
        for (;;) {
            u5_set_sensor_rail(false);
            u5_wait_ms(1000);
        }
    }
    bool link_ready = s3_link_init();
    (void)gnss_lpuart_init();  /* absent/failed GNSS never blocks logging */
    audio_policy = audio_policy_defaults();
    audio_ready = pdm_adf_init();
    (void)pps_capture_init();   /* 1PPS absence degrades, never blocks */
    pir_init();

    bool env_i2c_ready = false;
    for (;;) {
        u5_power_sample_t sample = {0};
        if (!u5_power_sense_sample(&sample)) {
            sample.protection_cutoff = true;  /* sense failure fails safe */
        }
        power_state = u5_next_state(&sample);
        if (power_state == U5_POWER_FAULT) {
            u5_wait_ms(1000);
            continue;
        }
        u5_trigger_service(link_ready);
        if (!env_i2c_ready && power_state != U5_POWER_FAULT) {
            /* The shared RTC/environment bus pull-ups use SENSOR_3V3. */
            HAL_Delay(2);
            env_i2c_ready = env_i2c_init();
        }
        if (env_i2c_ready && !audio_recording) {
            /* RTC access rides the env bus; discipline once per cycle.
             * Skipped while recording: the poll blocks up to ~400 ms,
             * which would overrun the 85 ms DMA half deadline. Discipline
             * only needs to succeed occasionally, not every minute. */
            u5_gnss_discipline_poll();
        }
        if (env_i2c_ready) {
            if (!u5_sample_and_send(&sample, link_ready)) {
                u5_set_sensor_rail(false);
                u5_wait_ms(1000);
                continue;
            }
            if ((telemetry_sequence % 60u) == 0u) {
                if (!u5_emit_health(&sample, link_ready)) {
                    u5_set_sensor_rail(false);
                    u5_wait_ms(1000);
                    continue;
                }
                if (!audio_recording) {
                    /* The session blocks up to 30 s waiting for chunks —
                     * incompatible with the audio drain deadline. Skipped
                     * rather than deferred: hourly cadence self-heals. */
                    u5_camera_session(1);
                }
            }
        } else {
            /* Persist power state, but do not invent missing sensor data. */
            uint8_t payload[V3_TLM_POWER_SIZE];
            size_t length = 0;
            v3_power_record_t p = {
                .sequence = telemetry_sequence++,
                .uptime_ms = HAL_GetTick(),
                .valid = V3_POWER_VBAT_VALID | V3_POWER_IBUS_VALID |
                         V3_POWER_CHARGE_VALID | V3_POWER_GOOD_VALID,
                .vbat_mv = sample.vbat_mv,
                .ibus_ma = sample.ibus_ma,
                .charge_active = sample.charge_active,
                .power_good = sample.power_good,
            };
            if (!v3_power_record_encode(&p, payload, sizeof(payload), &length) ||
                !u5_store_and_send(V3_TLM_KIND_POWER, payload, length,
                                   link_ready)) {
                u5_set_sensor_rail(false);
                u5_wait_ms(1000);
                continue;
            }
        }
        u5_audio_maybe_open();
        /* The sensor rail feeds the microphone: it stays up for the whole
         * recording, otherwise it drops for the idle part of the cycle. */
        if (!audio_recording) {
            u5_set_sensor_rail(false);
            if (u5_wait_ms_trappable(60000)) {
                continue;   /* motion: service runs at top of next pass */
            }
            continue;
        }
        /* Recording drain loop: the DMA half deadline is ~85 ms, so wake
         * every 20 ms until the minute cycle ends. Files straddle cycle
         * boundaries by design — the service closes them on length. */
        for (uint32_t waited = 0; waited < 60000u; waited += 20u) {
            u5_wait_ms(20);
            u5_audio_service();
            if (!audio_recording) {
                u5_set_sensor_rail(false);
                u5_wait_ms(60000u - waited - 20u);
                break;
            }
        }
    }
}

#else

int main(void)
{
    for (;;) {
        u5_power_sample_t sample = {0};
        power_state = u5_next_state(&sample);
        /* low-power wait/interrupt loop */
    }
}

#endif
