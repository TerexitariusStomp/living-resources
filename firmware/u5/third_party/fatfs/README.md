# FatFs dependency

This directory vendors the FatFs R0.15 with patch2 source shipped with
ESP-IDF 5.4.1 (`components/fatfs/src`). `ff.c`, `ff.h`, and `diskio.h`
retain ChaN's complete source notices and redistribution terms and carry
`LicenseRef-FatFs` to identify that bundled license. The local `ffconf.h` is
the EcoCell U5 configuration.

Only preformatted FAT12/16/32 media are supported. Firmware does not format,
partition, erase, or repair cards. exFAT and long file names are disabled.
