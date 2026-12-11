// SPDX-License-Identifier: AGPL-3.0-or-later
/* Wire-v3 records: epoch-time discipline, GNSS, health, triggers, deployment.
 * Payload v2 extends ENV/PWR with epoch metadata; v1 decoders keep working
 * because v2 appends fields and bumps the version byte only. */
#ifndef ECOCELL_V3_TELEMETRY2_H
#define ECOCELL_V3_TELEMETRY2_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define V3_TLM_KIND_GNSS 0x13u
#define V3_TLM_KIND_HEALTH 0x14u
#define V3_TLM_KIND_TRIG 0x15u
#define V3_TLM_KIND_DEPLOY 0x16u
#define V3_TLM_KIND_TIME_SYNC 0x20u
#define V3_TLM_KIND_CAM_PWR_REQ 0x21u
#define V3_TLM_KIND_CAM_PWR_GRANT 0x22u
#define V3_TLM_KIND_IMG_META 0x23u
#define V3_TLM_KIND_IMG_CHUNK 0x24u
#define V3_TLM_KIND_AUDIO_META 0x25u
#define V3_TLM_KIND_ACK 0x26u
#define V3_TLM_VERSION2 2u

/* clock_source values: quality ordering matters — higher is better. */
enum {
    V3_CLOCK_UPTIME = 0,   /* no absolute time */
    V3_CLOCK_RTC = 1,      /* RTC free-running since last sync */
    V3_CLOCK_GNSS_NMEA = 2,/* second-class, NMEA-disciplined */
    V3_CLOCK_GNSS_PPS = 3, /* ms-class, 1PPS input-capture disciplined */
};

#define V3_TLM2_EPOCH_SIZE 12u /* v2 extension appended to v1 ENV/PWR */
#define V3_TLM_GNSS_SIZE 30u
#define V3_TLM_HEALTH_SIZE 31u
#define V3_TLM_TRIG_SIZE 21u
#define V3_TLM_DEPLOY_SIZE 50u
#define V3_TLM_TIME_SIZE 18u

enum {
    V3_TRIG_AUDIO_ACTIVITY = 1,
    V3_TRIG_PIR = 2,
    V3_TRIG_BIO_WINDOW = 3,
    V3_TRIG_MANUAL = 4,
};

typedef struct {
    uint32_t sequence;
    uint32_t uptime_ms;
    uint32_t epoch_s;     /* seconds since 1970; 0 when unknown */
    uint16_t epoch_ms;    /* sub-second milliseconds 0..999 */
    uint8_t clock_source; /* V3_CLOCK_* */
} v3_epoch_t;

typedef struct {
    uint32_t sequence;
    v3_epoch_t time;
    int32_t lat_e7;
    int32_t lon_e7;
    uint8_t sats;
    uint16_t hdop_x10;
    uint8_t fix_valid;
} v3_gnss_record_t;

typedef struct {
    uint32_t sequence;
    v3_epoch_t time;
    uint16_t vbat_mv;
    uint32_t sd_free_kb;
    uint16_t fault_count;
    int16_t temp_c100;
    uint8_t clock_source;
    uint16_t uptime_days;
} v3_health_record_t;

typedef struct {
    uint32_t sequence;
    v3_epoch_t time;
    uint8_t source; /* V3_TRIG_* */
    uint16_t detail;
} v3_trig_record_t;

typedef struct {
    uint32_t sequence;
    v3_epoch_t time;
    uint8_t opening; /* 1 deploy-open, 0 deploy-close */
    int32_t lat_e7;  /* 0 when unknown */
    int32_t lon_e7;
    uint8_t consent_scope;
    uint8_t node_id[24]; /* zero-padded ascii */
} v3_deploy_record_t;

bool v3_epoch_encode(const v3_epoch_t *t, uint8_t *out);
bool v3_epoch_decode(const uint8_t *data, v3_epoch_t *t);
bool v3_epoch_valid(const v3_epoch_t *t);

bool v3_gnss_encode(const v3_gnss_record_t *r, uint8_t *out, size_t cap, size_t *written);
bool v3_gnss_decode(const uint8_t *data, size_t len, v3_gnss_record_t *r);
bool v3_health_encode(const v3_health_record_t *r, uint8_t *out, size_t cap, size_t *written);
bool v3_health_decode(const uint8_t *data, size_t len, v3_health_record_t *r);
bool v3_trig_encode(const v3_trig_record_t *r, uint8_t *out, size_t cap, size_t *written);
bool v3_trig_decode(const uint8_t *data, size_t len, v3_trig_record_t *r);
bool v3_deploy_encode(const v3_deploy_record_t *r, uint8_t *out, size_t cap, size_t *written);
bool v3_deploy_decode(const uint8_t *data, size_t len, v3_deploy_record_t *r);

#endif
