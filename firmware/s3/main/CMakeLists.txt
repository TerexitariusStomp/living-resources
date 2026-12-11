# SPDX-License-Identifier: AGPL-3.0-or-later
idf_component_register(
    SRCS "app_main.c" "../src/main.c" "../src/u5_link.c" "../src/cam_capture.c"
         "../src/nvs_prov.c" "../src/upload.c"
         "../src/wifi_lock.c"
         "../../common/c/v3_regulatory.c" "../../common/c/v3_frame.c"
         "../../common/c/v3_telemetry.c" "../../common/c/v3_chunk.c"
    INCLUDE_DIRS "../src" "../../common/c")
