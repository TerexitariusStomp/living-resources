# SPDX-License-Identifier: AGPL-3.0-or-later
"""Emit the EcoCell v3 logical connectivity schematic.

This is a design-capture scaffold, not a released fabrication schematic.
Pin identifiers are logical net endpoints until the U575/S3/RAK pin maps are
datasheet-verified in the production CubeMX/schematic pass.
"""

import os
import re
import uuid as U

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(
    HERE, "..", "..", "hardware", "release", "v3", "electrical",
    "ecocell-v3.kicad_sch"))
SHEET_UUID = str(U.uuid4())

COMPS = [
    ("U5", "STM32U575ZGT6 science MCU — pin map v1",
     "Package_QFP:LQFP-144_20x20mm_P0.5mm", [
        ("6", "SYS_3V3"), ("8", "RTC_FOUT"), ("9", "NC_U5_9"),
        ("16", "GND"), ("17", "SYS_3V3"), ("25", "U5_NRST"),
        ("26", "HYDRO_AIN"), ("27", "ULTRA_AIN"), ("28", "C4D_P"),
        ("29", "C4D_N"), ("30", "GND"), ("31", "GND"),
        ("32", "SYS_3V3"), ("33", "SYS_3V3"), ("34", "GNSS_1PPS"),
        ("35", "RTC_INT"), ("36", "U5_S3_TX"), ("37", "U5_S3_RX"),
        ("38", "GND"), ("39", "SYS_3V3"), ("40", "SENSOR_PWR_EN"),
        ("41", "LORA_PWR_EN"), ("42", "CAM_PWR_EN"), ("43", "S3_PWR_EN"),
        ("44", "VBAT_ADC"), ("45", "IBUS_ADC"), ("46", "PIR_WAKE"),
        ("47", "BAT_CUT_EN"), ("48", "GND"), ("51", "GND"),
        ("52", "SYS_3V3"), ("60", "PDM_CLK"), ("61", "GND"),
        ("62", "SYS_3V3"), ("63", "PDM_DATA"),
        ("69", "NC_U5_69"), ("70", "VCAP"), ("71", "GND"),
        ("72", "SYS_3V3"), ("73", "NC_U5_73"), ("77", "U5_UART_TX"),
        ("78", "U5_UART_RX"), ("83", "GND"), ("84", "SYS_3V3"), ("92", "GNSS_TX"),
        ("93", "GNSS_RX"), ("94", "GND"), ("95", "SYS_3V3"), ("98", "SDMMC_D0"),
        ("99", "SDMMC_D1"), ("100", "SD_CD"), ("101", "U5_RAK_TX"),
        ("102", "U5_RAK_RX"), ("103", "NC_U5_103"), ("104", "NC_U5_104"),
        ("105", "SWDIO"), ("106", "SYS_3V3"), ("107", "GND"),
        ("108", "SYS_3V3"), ("109", "SWCLK"), ("110", "NC_U5_110"),
        ("111", "SDMMC_D2"), ("112", "SDMMC_D3"), ("113", "SDMMC_CK"),
        ("116", "SDMMC_CMD"), ("120", "GND"), ("121", "SYS_3V3"),
        ("130", "GND"), ("131", "SYS_3V3"), ("136", "NC_U5_136"),
        ("138", "GND"), ("139", "I2C_ENV_SCL"), ("140", "I2C_ENV_SDA"),
        ("143", "GND"), ("144", "SYS_3V3")]),
    ("U_S3", "ESP32-S3FH4R2 — bare QFN-56 (Economic respin)", "Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP4x4mm", [
        ("1", "S3_RF_IN"), ("2", "SYS_3V3"), ("3", "SYS_3V3"),
        ("4", "S3_EN"), ("5", "S3_BOOT"), ("6", "NC_U_S3_6"),
        ("7", "NC_U_S3_7"), ("8", "NC_U_S3_8"), ("9", "CAM_D0"),
        ("10", "CAM_D1"), ("11", "CAM_D2"), ("12", "CAM_D3"),
        ("13", "CAM_XCLK"), ("14", "S3_RAK_TX"), ("15", "S3_RAK_RX"),
        ("16", "CAM_PCLK"), ("17", "CAM_VSYNC"), ("18", "CAM_HREF"),
        ("19", "CAM_SDA"), ("20", "SYS_3V3"), ("21", "CAM_D4"),
        ("22", "CAM_D5"), ("23", "CAM_D6"), ("24", "CAM_D7"),
        ("25", "USB_DM"), ("26", "USB_DP"), ("27", "CAM_SCL"),
        ("28", "NC_U_S3_28"), ("29", "SYS_3V3"), ("30", "NC_U_S3_30"),
        ("31", "NC_U_S3_31"), ("32", "NC_U_S3_32"), ("33", "NC_U_S3_33"),
        ("34", "NC_U_S3_34"), ("35", "NC_U_S3_35"), ("36", "NC_U_S3_36"),
        ("37", "PIR_WAKE"), ("38", "NC_U_S3_38"), ("39", "NC_U_S3_39"),
        ("40", "NC_U_S3_40"), ("41", "NC_U_S3_41"), ("42", "NC_U_S3_42"),
        ("43", "NC_U_S3_43"), ("44", "NC_U_S3_44"), ("45", "NC_U_S3_45"),
        ("46", "SYS_3V3"), ("47", "U5_S3_TX"), ("48", "U5_S3_RX"),
        ("49", "S3_UART_TX"), ("50", "S3_UART_RX"),
        ("51", "S3_STRAP45"), ("52", "S3_STRAP46"),
        ("53", "S3_XTAL_N"), ("54", "S3_XTAL_P"),
        ("55", "SYS_3V3"), ("56", "SYS_3V3"), ("57", "GND")]),
    ("U_LORA", "RAK3172-T-9-SM-NI — RUI3 bearer (Economic respin)", "RF_Module:RAK3172", [
        ("1", "U5_RAK_RX"), ("2", "U5_RAK_TX"), ("4", "S3_RAK_RX"),
        ("5", "S3_RAK_TX"), ("11", "GND"), ("12", "LORA_RF"),
        ("17", "GND"), ("18", "GND"), ("21", "RAK_BOOT"),
        ("22", "RAK_RST"), ("23", "GND"), ("24", "LORA_3V3"),
        ("28", "GND")]),
    ("U_CHG", "CN3165 1S solar/USB charger (verified pinout)", "Package_SO:ESOP-8", [
        ("P01", "NTC_BAT"), ("P02", "ISET"), ("P03", "GND"),
        ("P04", "VIN_5V"), ("P05", "VBAT_RAW"), ("P06", "NC_CHG_DONE"),
        ("P07", "CHG_STAT"), ("P08", "VBAT_RAW")]),
    ("U_PWR", "TPS63802DLAR buck-boost (verified pinout)", "Package_SON:VSON-10", [
        ("P01", "VIN_SENSE"), ("P02", "GND"), ("P03", "GND"),
        ("P04", "PWR_FB"), ("P05", "PWR_PG"), ("P06", "SYS_3V3"),
        ("P07", "SW_B"), ("P08", "GND"), ("P09", "SW_A"), ("P10", "VIN_SENSE")]),
    ("U_BPROT", "XB8089AF low-side battery protection SOP-8-PP (verified)", "Package_SO:ESOP-8", [
        ("P01", "BAT_VM"), ("P02", "BAT_VM"), ("P03", "BAT_VM"),
        ("P04", "BAT_VM"), ("P05", "GND"), ("P06", "VBAT_SNS"),
        ("P07", "GND"), ("P08", "GND")]),
    ("U_OR1", "LM66100 battery ideal path (verified pinout)", "Package_TO_SOT_SMD:SC-70-6", [
        ("P01", "VBAT_RAW"), ("P02", "GND"), ("P03", "BAT_CUT_EN"),
        ("P04", "GND"), ("P05", "GND"), ("P06", "VSYS_OR")]),
    ("U_LSW1", "LM66100 sensor-rail load switch", "Package_TO_SOT_SMD:SC-70-6", [
        ("P01", "SYS_3V3"), ("P02", "GND"), ("P03", "SENSOR_PWR_EN"),
        ("P04", "GND"), ("P05", "GND"), ("P06", "SENSOR_3V3")]),
    ("U_LSW2", "LM66100 lora-rail load switch", "Package_TO_SOT_SMD:SC-70-6", [
        ("P01", "SYS_3V3"), ("P02", "GND"), ("P03", "LORA_PWR_EN"),
        ("P04", "GND"), ("P05", "GND"), ("P06", "LORA_3V3")]),
    ("U_LSW3", "LM66100 camera-rail load switch", "Package_TO_SOT_SMD:SC-70-6", [
        ("P01", "SYS_3V3"), ("P02", "GND"), ("P03", "CAM_PWR_EN"),
        ("P04", "GND"), ("P05", "GND"), ("P06", "CAM_3V3")]),
    ("U_ISNS", "INA180A4 current telemetry (pinout A — verify orderable)", "Package_TO_SOT_SMD:SOT-23-5", [
        ("P01", "IBUS_ADC"), ("P02", "GND"), ("P03", "VSYS_OR"),
        ("P04", "VIN_SENSE"), ("P05", "SYS_3V3")]),
    ("U_RTC", "RX8900CE DTCXO RTC (verified pinout)", "Package_SON:SON-10", [
        ("P01", "SYS_3V3"), ("P02", "SYS_3V3"), ("P03", "SYS_3V3"),
        ("P04", "RTC_FOUT"), ("P05", "I2C_ENV_SCL"), ("P06", "NC_T1"),
        ("P07", "I2C_ENV_SDA"), ("P08", "NC_T2"), ("P09", "GND"),
        ("P10", "RTC_INT")]),
    ("U_GNSS", "ATGM332D-6N-74 GNSS (verified pinout)", "Module:ATGM332D-6N", [
        ("P03", "GNSS_1PPS"), ("P10", "GND"), ("P11", "GNSS_ANT"),
        ("P12", "GND"), ("P13", "GND"), ("P20", "GNSS_TX"),
        ("P21", "GNSS_RX"), ("P22", "SYS_3V3"), ("P23", "SENSOR_3V3"),
        ("P24", "GND")]),
    ("MK1", "T5837 PDM mic (verified 7-pin)", "Sensor_Audio:T5837", [
        ("P01", "PDM_DATA"), ("P02", "GND"), ("P03", "GND"),
        ("P04", "GND"), ("P05", "GND"), ("P06", "PDM_CLK"),
        ("P07", "SENSOR_3V3")]),
    ("U_ENV", "SHT40-AD1B-R2 humidity/temperature (Economic respin)", "Sensor_Humidity:SHT4x", [
        ("1", "I2C_ENV_SDA"), ("2", "I2C_ENV_SCL"),
        ("3", "SYS_3V3"), ("4", "GND")]),
    ("U_BARO", "HP203B pressure QFN-8 (verified pinout)", "Sensor:HP203B", [
        ("P01", "NC_BARO_INT1"), ("P02", "GND"), ("P03", "SYS_3V3"),
        ("P04", "NC"), ("P05", "I2C_ENV_SCL"), ("P06", "I2C_ENV_SDA"),
        ("P07", "NC_BARO_INT0"), ("P08", "SYS_3V3")]),
    ("U_LIGHT", "BH1730FVC light WSOF6 (verified pinout)", "Sensor:BH1730FVC", [
        ("P01", "SYS_3V3"), ("P02", "LIGHT_INT"), ("P03", "GND"),
        ("P04", "I2C_ENV_SDA"), ("P05", "SYS_3V3"), ("P06", "I2C_ENV_SCL")]),
    ("U_AFE1", "TLV9062 external ultrasonic/analog AFE", "Package_SO:SOIC-8", [
        ("P01", "ULTRA_AIN"), ("P02", "HYDRO_AIN"), ("P03", "AFE_BIAS"),
        ("P04", "GND"), ("P05", "C4D_P"), ("P06", "C4D_N"),
        ("P07", "NC_AFE_OUT2"), ("P08", "SENSOR_3V3")]),
    ("J_USB", "USB-C USB2/power", "Connector_USB:USB-C_6P", [
        ("P01", "VIN_RAW"), ("P02", "USB_DP"), ("P03", "USB_DM"),
        ("P04", "CC1_RD"), ("P05", "CC2_RD"), ("P06", "GND")]),
    ("J_SOLAR", "5V-class solar input", "Connector:Solar_2P", [
        ("P01", "VIN_RAW"), ("P02", "GND")]),
    ("J_BAT", "approved 1S pack + NTC", "Connector:Battery_3P", [
        ("P01", "VBAT_RAW"), ("P02", "BAT_VM"), ("P03", "NTC_BAT")]),
    ("J_SD", "microSD", "Connector_Card:microSD", [
        ("P01", "SDMMC_D2"), ("P02", "SDMMC_D3"), ("P03", "SDMMC_CMD"),
        ("P04", "SYS_3V3"), ("P05", "SDMMC_CK"), ("P06", "GND"),
        ("P07", "SDMMC_D0"), ("P08", "SDMMC_D1"), ("P09", "SD_CD")]),
    ("J_CAM", "OV2640 24-pin module (3.3V onboard-regulated variant)", "Connector:FPC_24", [
        ("P01", "NC_CAM_STROBE"), ("P02", "GND"), ("P03", "CAM_SDA"),
        ("P04", "CAM_3V3"), ("P05", "CAM_SCL"), ("P06", "CAM_RST"),
        ("P07", "CAM_VSYNC"), ("P08", "GND"), ("P09", "CAM_HREF"),
        ("P10", "CAM_3V3"), ("P11", "CAM_3V3"), ("P12", "CAM_D7"),
        ("P13", "CAM_XCLK"), ("P14", "CAM_D6"), ("P15", "GND"),
        ("P16", "CAM_D5"), ("P17", "CAM_PCLK"), ("P18", "CAM_D4"),
        ("P19", "CAM_D0"), ("P20", "CAM_D3"), ("P21", "CAM_D1"),
        ("P22", "CAM_D2"), ("P23", "NC_CAM_Y1"), ("P24", "NC_CAM_Y0")]),
    ("J_HYD", "hydrophone/external ultrasonic head", "Connector:Wet_4P", [
        ("P01", "HYDRO_AIN"), ("P02", "ULTRA_AIN"), ("P03", "SENSOR_3V3"),
        ("P04", "GND")]),
    ("J_C4D", "C4D/CTD head", "Connector:Wet_6P", [
        ("P01", "C4D_P"), ("P02", "C4D_N"), ("P03", "I2C_ENV_SDA"),
        ("P04", "I2C_ENV_SCL"), ("P05", "SENSOR_3V3"), ("P06", "GND")]),
    ("J_PIR", "PIR sensor", "Connector:PIR_3P", [
        ("P01", "SENSOR_3V3"), ("P02", "GND"), ("P03", "PIR_WAKE")]),
    ("J_ANT_LORA", "approved LoRa antenna path (RF solder pad on -NI module)", "RF_Connector:IPEX", [
        ("P01", "LORA_RF"), ("P02", "GND")]),
    ("J_S3_ANT", "2.4GHz WiFi/BT antenna path (hand-fit)", "RF_Connector:IPEX", [
        ("P01", "S3_RF"), ("P02", "GND")]),
    ("TP_U5", "U5 production pogo/debug", "TestPoint:Array_6", [
        ("P01", "SYS_3V3"), ("P02", "GND"), ("P03", "SWDIO"),
        ("P04", "SWCLK"), ("P05", "U5_NRST"), ("P06", "U5_UART_TX")]),
    ("TP_S3", "S3 production pogo/debug", "TestPoint:Array_6", [
        ("P01", "SYS_3V3"), ("P02", "GND"), ("P03", "S3_EN"),
        ("P04", "S3_BOOT"), ("P05", "S3_UART_TX"), ("P06", "S3_UART_RX")]),
    ("F1", "input polyfuse 0.75A", "Fuse:PTC_1206", [
        ("P01", "VIN_RAW"), ("P02", "VIN_5V")]),
    ("D1", "input TVS SMAJ5.0A", "Diode_SMD:D_SMA", [
        ("P01", "GND"), ("P02", "VIN_RAW")]),
    ("L_PWR", "TPS63802 inductor", "Inductor_SMD:Power", [
        ("P01", "SW_A"), ("P02", "SW_B")]),
    ("R1", "USB CC1 Rd 5.1k", "Resistor_SMD:R_0603", [("P01", "CC1_RD"), ("P02", "GND")]),
    ("R2", "USB CC2 Rd 5.1k", "Resistor_SMD:R_0603", [("P01", "CC2_RD"), ("P02", "GND")]),
    ("R3", "CN3165 pack NTC bias 10k", "Resistor_SMD:R_0603", [("P01", "VIN_5V"), ("P02", "NTC_BAT")]),
    ("R4", "CN3165 ISET 2k", "Resistor_SMD:R_0603", [("P01", "ISET"), ("P02", "GND")]),
    ("R5", "I2C SDA pull-up 4.7k", "Resistor_SMD:R_0603", [("P01", "I2C_ENV_SDA"), ("P02", "SYS_3V3")]),
    ("R6", "I2C SCL pull-up 4.7k", "Resistor_SMD:R_0603", [("P01", "I2C_ENV_SCL"), ("P02", "SYS_3V3")]),
] + [
    (f"C{i}", "100nF 0603 decoupling", "Capacitor_SMD:C_0603",
     [("P01", "SYS_3V3"), ("P02", "GND")]) for i in range(1, 9)
] + [
    ("C9", "2.2uF 0805 VCAP", "Capacitor_SMD:C_0805", [("P01", "VCAP"), ("P02", "GND")]),
    ("C10", "100nF 0603 S3 supply", "Capacitor_SMD:C_0603", [("P01", "SYS_3V3"), ("P02", "GND")]),
    ("C11", "100nF 0603 S3 supply", "Capacitor_SMD:C_0603", [("P01", "SYS_3V3"), ("P02", "GND")]),
    ("C12", "10uF 0805 S3 bulk", "Capacitor_SMD:C_0805", [("P01", "SYS_3V3"), ("P02", "GND")]),
    ("C13", "100nF 0603 LoRa rail", "Capacitor_SMD:C_0603", [("P01", "LORA_3V3"), ("P02", "GND")]),
] + [
    (f"C{i}", "100nF 0603 sensor rail", "Capacitor_SMD:C_0603",
     [("P01", "SENSOR_3V3"), ("P02", "GND")]) for i in range(14, 20)
] + [
    ("C20", "10uF 0805 VIN", "Capacitor_SMD:C_0805", [("P01", "VIN_5V"), ("P02", "GND")]),
    ("C21", "10uF 0805 VIN", "Capacitor_SMD:C_0805", [("P01", "VIN_5V"), ("P02", "GND")]),
    ("C22", "22uF 0805 SYS_3V3", "Capacitor_SMD:C_0805", [("P01", "SYS_3V3"), ("P02", "GND")]),
    ("C23", "22uF 0805 SYS_3V3", "Capacitor_SMD:C_0805", [("P01", "SYS_3V3"), ("P02", "GND")]),
    ("C24", "10uF 0805 VBAT", "Capacitor_SMD:C_0805", [("P01", "VBAT_RAW"), ("P02", "GND")]),
    # ESP32-S3FH4R2 support network (Economic respin)
    ("Y1", "40MHz 3225 crystal ±10ppm", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", [
        ("1", "S3_XTAL_P"), ("2", "GND"), ("3", "S3_XTAL_N"), ("4", "GND")]),
    ("C25", "100nF 0603 VDD3P3", "Capacitor_SMD:C_0603", [("P01", "SYS_3V3"), ("P02", "GND")]),
    ("C26", "100nF 0603 VDD3P3_RTC", "Capacitor_SMD:C_0603", [("P01", "SYS_3V3"), ("P02", "GND")]),
    ("C27", "100nF 0603 VDD_SPI", "Capacitor_SMD:C_0603", [("P01", "SYS_3V3"), ("P02", "GND")]),
    ("C28", "100nF 0603 VDD3P3_CPU", "Capacitor_SMD:C_0603", [("P01", "SYS_3V3"), ("P02", "GND")]),
    ("C29", "100nF 0603 VDDA", "Capacitor_SMD:C_0603", [("P01", "SYS_3V3"), ("P02", "GND")]),
    ("C30", "100nF 0603 VDDA", "Capacitor_SMD:C_0603", [("P01", "SYS_3V3"), ("P02", "GND")]),
    ("C31", "10uF 0805 S3 bulk", "Capacitor_SMD:C_0805", [("P01", "SYS_3V3"), ("P02", "GND")]),
    ("C32", "18pF C0G 0603 XTAL load", "Capacitor_SMD:C_0603", [("P01", "S3_XTAL_P"), ("P02", "GND")]),
    ("C33", "18pF C0G 0603 XTAL load", "Capacitor_SMD:C_0603", [("P01", "S3_XTAL_N"), ("P02", "GND")]),
    ("C34", "1uF 0603 CHIP_PU delay", "Capacitor_SMD:C_0603", [("P01", "S3_EN"), ("P02", "GND")]),
    ("R7", "CHIP_PU pull-up 10k", "Resistor_SMD:R_0603", [("P01", "SYS_3V3"), ("P02", "S3_EN")]),
    ("R8", "GPIO0 boot pull-up 10k", "Resistor_SMD:R_0603", [("P01", "SYS_3V3"), ("P02", "S3_BOOT")]),
    ("R9", "GPIO45 VDD_SPI strap pull-down 10k", "Resistor_SMD:R_0603", [("P01", "S3_STRAP45"), ("P02", "GND")]),
    ("R10", "GPIO46 boot-mode strap pull-down 10k", "Resistor_SMD:R_0603", [("P01", "S3_STRAP46"), ("P02", "GND")]),
    ("R11", "LNA_IN series 0R (RF match TBD at bring-up)", "Resistor_SMD:R_0603", [("P01", "S3_RF_IN"), ("P02", "S3_RF")]),
    ("R12", "TPS63802 FB high 560k", "Resistor_SMD:R_0603", [("P01", "SYS_3V3"), ("P02", "PWR_FB")]),
    ("R13", "TPS63802 FB low 100k", "Resistor_SMD:R_0603", [("P01", "PWR_FB"), ("P02", "GND")]),
    ("R14", "input shunt 20mR 0805", "Resistor_SMD:R_0805", [("P01", "VSYS_OR"), ("P02", "VIN_SENSE")]),
    ("R15", "BAT_CUT_EN pull-down 100k", "Resistor_SMD:R_0603", [("P01", "BAT_CUT_EN"), ("P02", "GND")]),
    ("R16", "XB8089 VDD filter 1k", "Resistor_SMD:R_0603", [("P01", "VBAT_RAW"), ("P02", "VBAT_SNS")]),
    ("R17", "SENSOR_PWR_EN pull-up 100k", "Resistor_SMD:R_0603", [("P01", "SENSOR_PWR_EN"), ("P02", "SYS_3V3")]),
    ("R18", "LORA_PWR_EN pull-up 100k", "Resistor_SMD:R_0603", [("P01", "LORA_PWR_EN"), ("P02", "SYS_3V3")]),
    ("R19", "CAM_PWR_EN pull-up 100k", "Resistor_SMD:R_0603", [("P01", "CAM_PWR_EN"), ("P02", "SYS_3V3")]),
    ("R20", "camera RESET pull-up 10k", "Resistor_SMD:R_0603", [("P01", "CAM_RST"), ("P02", "CAM_3V3")]),
    ("R21", "RAK RST pull-up 10k", "Resistor_SMD:R_0603", [("P01", "RAK_RST"), ("P02", "LORA_3V3")]),
    ("R22", "RAK BOOT pull-down 10k", "Resistor_SMD:R_0603", [("P01", "RAK_BOOT"), ("P02", "GND")]),
    ("R23", "VBAT divider high 100k", "Resistor_SMD:R_0603", [("P01", "VBAT_RAW"), ("P02", "VBAT_ADC")]),
    ("R24", "VBAT divider low 100k", "Resistor_SMD:R_0603", [("P01", "VBAT_ADC"), ("P02", "GND")]),
    ("C35", "100nF 0603 XB8089 VDD filter", "Capacitor_SMD:C_0603", [("P01", "VBAT_SNS"), ("P02", "GND")]),
    ("C36", "100nF 0603 camera rail", "Capacitor_SMD:C_0603", [("P01", "CAM_3V3"), ("P02", "GND")]),
    ("J_ANT_GNSS", "GNSS passive antenna IPEX", "RF_Connector:IPEX", [
        ("P01", "GNSS_ANT"), ("P02", "GND")]),
]

P = 2.54
BW = 34 * P
HDR = ('(kicad_sch (version 20250114) (generator "gen_v3_sch")\n'
       '\t(generator_version "9.0")\n\t(uuid "%s")\n\t(paper "A3")\n'
       '\t(title_block (title "ecocell-v3 — logical connectivity scaffold") (company "living-resources") (rev "DRAFT-A"))\n'
       '\t(lib_symbols\n' % SHEET_UUID)


def box_symbol(ref, value, fp, pins):
    n = len(pins); half = (n + 1) // 2
    h = max(half, n - half) * P * 2 + P * 4; top = h / 2
    stem = re.sub(r'[^A-Za-z0-9_]', '_', ref)
    s = [f'\t\t(symbol "gen:{stem}" (pin_numbers (hide yes)) (pin_names (offset 0.508) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)']
    s.append(f'\t\t\t(property "Reference" "{ref}" (at 0 {top + P * 2:g} 0) (effects (font (size 1.27 1.27))))')
    s.append(f'\t\t\t(property "Value" "{value.replace(chr(34), chr(39))}" (at 0 {top + P:g} 0) (effects (font (size 1.27 1.27))))')
    s.append(f'\t\t\t(property "Footprint" "{fp}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    s.append('\t\t\t(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    s.append(f'\t\t\t(symbol "{stem}_0_1"')
    s.append(f'\t\t\t\t(rectangle (start {-BW/2:g} {top-P*2:g}) (end {BW/2:g} {-top+P*2:g}) (stroke (width 0.254) (type default)) (fill (type background)))')
    s.append('\t\t\t)')
    s.append(f'\t\t\t(symbol "{stem}_1_1"')
    for i, (pn, net) in enumerate(pins):
        left = i < half; row = i if left else i - half; side = -1 if left else 1
        px = side * (BW / 2 + P * 2); py = top - P * 3 - row * P * 2; rot = 0 if left else 180
        s.append(f'\t\t\t\t(pin passive line (at {px:g} {py:g} {rot}) (length {P*2:g}) (name "{net.replace(chr(34), chr(39))}" (effects (font (size 0.9 0.9)))) (number "{pn}" (effects (font (size 0.9 0.9)))))')
    s += ['\t\t\t)', '\t\t)']
    return '\n'.join(s), pins, half, top


body = [HDR]; instances = []; labels = []
cols, gap_x, gap_y = 5, 80 * P, 60 * P
for i, (ref, value, fp, pins) in enumerate(COMPS):
    sym, pins, half, top = box_symbol(ref, value, fp, pins)
    body.append(sym)
    cx = 40 * P + (i % cols) * gap_x; cy = 40 * P + (i // cols) * gap_y
    stem = re.sub(r'[^A-Za-z0-9_]', '_', ref); lib_id = 'gen:' + stem
    inst = [f'\t(symbol (lib_id "{lib_id}") (at {cx:g} {cy:g} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)']
    inst.append(f'\t\t(uuid "{U.uuid4()}")')
    inst.append(f'\t\t(property "Reference" "{ref}" (at {cx:g} {cy+top+P*2:g} 0) (effects (font (size 1.27 1.27))))')
    inst.append(f'\t\t(property "Value" "{value.replace(chr(34), chr(39))}" (at {cx:g} {cy+top+P:g} 0) (effects (font (size 1.27 1.27))))')
    inst.append(f'\t\t(property "Footprint" "{fp}" (at {cx:g} {cy:g} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    inst.append(f'\t\t(property "Datasheet" "~" (at {cx:g} {cy:g} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    for pn, _ in pins:
        inst.append(f'\t\t(pin "{pn}" (uuid "{U.uuid4()}"))')
    inst.append(f'\t\t(instances (project "ecocell-v3" (path "/{SHEET_UUID}" (reference "{ref}") (unit 1))))')
    inst.append('\t)'); instances.append('\n'.join(inst))
    for j, (pn, net) in enumerate(pins):
        left = j < half; row = j if left else j - half; side = -1 if left else 1
        px = cx + side * (BW / 2 + P * 2); py = cy - (top - P * 3 - row * P * 2); rot = 180 if left else 0
        labels.append(f'\t(label "{net}" (at {px:g} {py:g} {rot}) (fields_autoplaced yes) (effects (font (size 1.0 1.0)) (justify {"right" if left else "left"} bottom)) (uuid "{U.uuid4()}"))')
body.append('\t)')
out = '\n'.join(body) + '\n' + '\n'.join(instances) + '\n' + '\n'.join(labels) + '\n\t(sheet_instances (path "/" (page "1")))\n)\n'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w').write(out)
print('wrote', OUT, len(COMPS), 'components')
