# EcoCell v3 PCB constraints

Draft engineering constraints; not released for fabrication.

- two-layer FR4 preferred; four layers only if RF/SDMMC integrity cannot be achieved within cost targets
- single-sided assembly target
- WROOM and RAK modules placed on separate board edges with antenna keepouts and no routing under antenna regions unless module docs permit
- RAK RF path at 50 Ω from module pad/IPEX to bulkhead/pigtail
- U5 MDF/PDM clock and data routed away from switcher/RF aggressors
- SDMMC route length/skew per STM32 guidance; ground reference continuous
- TPS63802 hot loop minimized; charger and switching heat kept away from microphone and pack NTC path
- battery connector, solar connector, and wet-side harnesses mechanically retained and potted/strain-relieved
- programming/debug through pogo pads: U5 SWD/UART, S3 UART0/boot, rail/current points
- fiducials and tooling strips selected to support all shortlisted turnkey vendors
- no soldermask-defined antenna structures and no test coupon-only RF assumptions
