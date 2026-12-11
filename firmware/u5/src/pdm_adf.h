// SPDX-License-Identifier: AGPL-3.0-or-later
/* SPH0641LU4H-1 PDM mic via ADF1: PE9=CCK0, PE10=SDI0 (AF3). */
#ifndef ECOCELL_U5_PDM_ADF_H
#define ECOCELL_U5_PDM_ADF_H

#include <stdbool.h>
#include <stdint.h>

bool pdm_adf_init(void);
bool pdm_adf_start(void);
bool pdm_adf_read(int32_t *sample, uint32_t to_ms);
void pdm_adf_stop(void);

/* Circular-DMA acquisition (LPDMA1 linked-list, vendor reference pattern
 * from STM32CubeU5 ADF_AudioSoundDetector). The DMA fills a two-half
 * buffer at ~48 kHz; the consumer must call pdm_adf_consume often enough
 * to drain each half before the DMA wraps — half period is ~85 ms. */
bool pdm_adf_start_dma(void);
void pdm_adf_stop_dma(void);

/* Copy up to max samples as saturated 16-bit PCM. Returns the count
 * copied (0 when no half is ready). *overruns, when non-NULL, receives
 * the number of half-buffer overruns since the previous call — a nonzero
 * value means audio was lost and the file is discontinuous.
 *
 * Sample scaling is analytic: the SINC4/64 + reshape chain is a signed
 * ~25-bit value right-aligned in the FIFO word, shifted down by 9 to
 * 16-bit full scale. Absolute SPL calibration uses the SPH0641LU4H-1
 * datasheet sensitivity (-26 dBFS/Pa -> 0 dBFS = 120 dB SPL peak) and is
 * a mandatory first-article calibrator measurement — see pdm_adf.c. */
uint32_t pdm_adf_consume(int16_t *out, uint32_t max, uint32_t *overruns);

#endif
