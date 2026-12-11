// SPDX-License-Identifier: AGPL-3.0-or-later
/* OV2640 capture through the board's 24-pin FPC (ESP32-CAM flex pinout).
 * Pin assignment is copper-verified in electrical/PIN-MAP.csv; RESET and
 * PWDN are not firmware-controlled — the U5's camera power-domain switch
 * is the hardware reset mechanism, so a fresh capture session always
 * follows a rail power cycle initiated by the U5. */
#ifndef ECOCELL_S3_CAM_CAPTURE_H
#define ECOCELL_S3_CAM_CAPTURE_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* Initialize the sensor. Must be called after the camera domain rail has
 * been powered by the U5 (the SCCB bus simply NACKs before then). */
bool cam_capture_init(void);

/* Capture one JPEG. Returns the frame length and transfers buffer
 * ownership conceptually — call cam_capture_release() after use. */
size_t cam_capture_jpeg(const uint8_t **buf);
void cam_capture_release(void);

#endif
