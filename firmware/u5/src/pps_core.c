// SPDX-License-Identifier: AGPL-3.0-or-later
#include "pps_core.h"

void pps_update(pps_discipline_t *d, uint32_t tick, uint32_t epoch_s)
{
    if (!d || !epoch_s || !d->tick_hz) { return; }
    if (!d->synced) {
        d->epoch_s_at_sync = epoch_s;
        d->tick_at_sync = tick;
        d->drift_ppb = 0;
        d->synced = true;
        return;
    }
    uint32_t dtick = tick - d->tick_at_sync;
    uint32_t depoch = epoch_s - d->epoch_s_at_sync;
    /* update drift only over multi-second spans to avoid quantization noise */
    if (depoch >= 10u && depoch < 86400u) {
        int64_t expected = (int64_t)depoch * (int64_t)d->tick_hz;
        int64_t err = (int64_t)dtick - expected;
        d->drift_ppb = (int32_t)((err * 1000000000ll) / expected);
    }
    /* re-anchor at every edge: drift applies only since the last sync */
    d->epoch_s_at_sync = epoch_s;
    d->tick_at_sync = tick;
}

bool pps_to_epoch(const pps_discipline_t *d, uint32_t tick,
                  uint32_t *epoch_s, uint16_t *epoch_ms)
{
    if (!d || !d->synced || !epoch_s || !epoch_ms || !d->tick_hz) {
        return false;
    }
    uint32_t dtick = tick - d->tick_at_sync;
    /* correct elapsed ticks for measured drift */
    int64_t corrected = (int64_t)dtick -
        ((int64_t)dtick * d->drift_ppb) / 1000000000ll;
    uint32_t elapsed_s = (uint32_t)(corrected / (int64_t)d->tick_hz);
    int64_t rem = corrected % (int64_t)d->tick_hz;
    *epoch_s = d->epoch_s_at_sync + elapsed_s;
    *epoch_ms = (uint16_t)((rem * 1000) / (int64_t)d->tick_hz);
    return true;
}
