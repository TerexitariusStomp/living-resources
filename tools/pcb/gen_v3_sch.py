# SPDX-License-Identifier: AGPL-3.0-or-later
"""Emit the EcoCell v3.2 connectivity schematic from the controlled net map.

This generated schematic is a connectivity record; verify it in KiCad and
against the manufacturer pin tables before each manufacturing release.
"""

import csv
import os
import re
import uuid as U

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(
    HERE, "..", "..", "hardware", "release", "v3", "electrical",
    "ecocell-v3.kicad_sch"))
OUT_DIR = os.path.dirname(OUT)
SYM_OUT = os.path.join(OUT_DIR, "gen.kicad_sym")
SYM_LIB_TABLE = os.path.join(OUT_DIR, "sym-lib-table")
FP_LIB_TABLE = os.path.join(OUT_DIR, "fp-lib-table")
REFERENCE_MAP_PATH = os.path.join(OUT_DIR, "REFERENCE-MAP.csv")
SHEET_UUID = str(U.uuid4())

with open(REFERENCE_MAP_PATH, newline="") as f:
    REFERENCE_MAP = {
        row["LegacyRef"]: row["Reference"]
        for row in csv.DictReader(f)
    }

FOOTPRINT_MAP = {
    "Package_SO:ESOP-8":
        "Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.514x3.2mm",
    "Package_SON:VSON-10":
        "Package_SON:VSON-10-1EP_3x3mm_P0.5mm_EP1.65x2.4mm",
    "Package_SON:SON-10":
        "EcoCell:OSC-SMD_10P-L3.2-W2.5-BL_RX8130CE",
    "Package_TO_SOT_SMD:SC-70-6":
        "Package_TO_SOT_SMD:SOT-363_SC-70-6",
    "Package_SO:SOIC-8": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    "Sensor:HP203B": "EcoCell:QFN-8_HP203B",
    "Sensor:BH1730FVC": "EcoCell:WSOF-6_L2.6-W1.6-P0.50-BL-EP",
    "Sensor_Audio:SPH0641LU4H-1":
        "EcoCell:Knowles_LGA-5_3.5x2.65mm",
    "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12":
        "EcoCell:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
    "Sensor_Humidity:SHT4x":
        "Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad",
    "Module:ATGM332D-6N": "EcoCell:WIRELM-SMD_ATGM332D-6N-74",
    "Connector:Solar_2P":
        "Connector_JST:JST_PH_B2B-PH-SM4-TB_1x02-1MP_P2.00mm_Vertical",
    "Connector:Battery_3P":
        "Connector_JST:JST_PH_B3B-PH-SM4-TB_1x03-1MP_P2.00mm_Vertical",
    "Connector:Wet_4P":
        "Connector_JST:JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical",
    "Connector:Wet_6P":
        "Connector_JST:JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical",
    "Connector:PIR_3P":
        "Connector_JST:JST_GH_BM03B-GHS-TBT_1x03-1MP_P1.25mm_Vertical",
    "Connector_Card:microSD":
        "Connector_Card:microSD_HC_Molex_104031-0811",
    "Connector_FFC-FPC:Amphenol_F32R-1A7H1-11024_1x24-1MP_P0.50mm_Horizontal":
        "Connector_FFC-FPC:Amphenol_F32R-1A7x1-11024_1x24-1MP_P0.5mm_Horizontal",
    "RF_Connector:IPEX":
        "Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical",
    "Fuse:PTC_1206": "Fuse:Fuse_1206_3216Metric",
    "Inductor_SMD:Power": "EcoCell:L_6.3x6.3_H3",
    "Resistor_SMD:R_0603": "Resistor_SMD:R_0603_1608Metric",
    "Resistor_SMD:R_0805": "Resistor_SMD:R_0805_2012Metric",
    "Capacitor_SMD:C_0603": "Capacitor_SMD:C_0603_1608Metric",
    "Capacitor_SMD:C_0805": "Capacitor_SMD:C_0805_2012Metric",
    "TestPoint:Array_6": "",
}

COMPS = [
    ("U5", "STM32U575ZGT6 science MCU",
     "Package_QFP:LQFP-144_20x20mm_P0.5mm", [
        ("6", "SYS_3V3"), ("8", "RTC_FOUT"), ("9", "NC_U5_9"),
        ("16", "GND"), ("17", "SYS_3V3"), ("25", "U5_NRST"),
        ("26", "HYDRO_AIN"), ("27", "ULTRA_AIN"), ("28", "C4D_P"),
        ("29", "C4D_N"), ("30", "GND"), ("31", "GND"),
        ("32", "SYS_3V3"), ("33", "SYS_3V3"), ("34", "GNSS_1PPS"),
        ("35", "RTC_INT"), ("36", "U5_S3_TX"), ("37", "U5_S3_RX"),
        ("38", "GND"), ("39", "SYS_3V3"), ("40", "SENSOR_PWR_EN"),
        ("41", "LORA_PWR_EN"), ("42", "CAM_PWR_EN"), ("43", "CHG_STAT"),
        ("44", "VBAT_ADC"), ("45", "IBUS_ADC"), ("46", "PIR_WAKE"),
        ("47", "PWR_PG"), ("48", "GND"), ("51", "GND"),
        ("52", "SYS_3V3"), ("60", "PDM_CLK"), ("61", "GND"),
        ("62", "SYS_3V3"), ("63", "PDM_DATA"),
        ("69", "LIGHT_INT"), ("70", "VCAP"), ("71", "GND"),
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
        ("1", "NTC_BAT"), ("2", "ISET"), ("3", "GND"),
        ("4", "VIN_5V"), ("5", "VBAT_RAW"), ("6", "NC_CHG_DONE"),
        ("7", "CHG_STAT"), ("8", "VBAT_RAW"), ("9", "GND")]),
    ("U_PWR", "TPS63802DLAR buck-boost (verified pinout)", "Package_SON:VSON-10", [
        ("1", "VIN_SENSE"), ("2", "GND"), ("3", "GND"),
        ("4", "PWR_FB"), ("5", "PWR_PG"), ("6", "SYS_3V3"),
        ("7", "SW_B"), ("8", "GND"), ("9", "SW_A"), ("10", "VIN_SENSE"),
        ("11", "GND")]),
    ("U_BPROT", "XB8089AF low-side battery protection SOP-8-PP (verified)", "Package_SO:ESOP-8", [
        ("1", "BAT_VM"), ("2", "BAT_VM"), ("3", "BAT_VM"),
        ("4", "BAT_VM"), ("5", "GND"), ("6", "VBAT_SNS"),
        ("7", "GND"), ("8", "GND"), ("9", "GND")]),
    ("U_OR1", "LM66100 USB/battery ideal-diode OR", "Package_TO_SOT_SMD:SC-70-6", [
        ("1", "VBAT_RAW"), ("2", "GND"), ("3", "VIN_5V"),
        ("4", "GND"), ("5", "GND"), ("6", "VSYS_OR")]),
    ("U_OR2", "LM66100 USB/battery ideal-diode OR", "Package_TO_SOT_SMD:SC-70-6", [
        ("1", "VIN_5V"), ("2", "GND"), ("3", "VBAT_RAW"),
        ("4", "GND"), ("5", "GND"), ("6", "VSYS_OR")]),
    ("U_LSW1", "TPS22918 sensor-domain load switch", "Package_TO_SOT_SMD:SOT-23-6", [
        ("1", "SYS_3V3"), ("2", "GND"), ("3", "SENSOR_PWR_EN"),
        ("4", "NC_U_LSW1_4"), ("5", "SENSOR_3V3"), ("6", "SENSOR_3V3")]),
    ("U_LSW2", "TPS22918 LoRa-domain load switch", "Package_TO_SOT_SMD:SOT-23-6", [
        ("1", "SYS_3V3"), ("2", "GND"), ("3", "LORA_PWR_EN"),
        ("4", "NC_U_LSW2_4"), ("5", "LORA_3V3"), ("6", "LORA_3V3")]),
    ("U_LSW3", "TPS22918 camera-domain load switch", "Package_TO_SOT_SMD:SOT-23-6", [
        ("1", "SYS_3V3"), ("2", "GND"), ("3", "CAM_PWR_EN"),
        ("4", "NC_U_LSW3_4"), ("5", "CAM_3V3"), ("6", "CAM_3V3")]),
    ("U6", "XC6206P282MR camera 2.8V LDO", "Package_TO_SOT_SMD:SOT-23", [
        ("1", "GND"), ("2", "CAM_2V8"), ("3", "CAM_3V3")]),
    ("U7", "XC6206P122MR-G camera 1.2V LDO", "Package_TO_SOT_SMD:SOT-23", [
        ("1", "GND"), ("2", "CAM_1V2"), ("3", "CAM_3V3")]),
    ("U8", "USBLC6-2SC6 USB data ESD protection", "Package_TO_SOT_SMD:SOT-23-6", [
        ("1", "USB_DP_CONN"), ("2", "GND"), ("3", "USB_DM_CONN"),
        ("4", "USB_DM_ESD"), ("5", "VIN_RAW"), ("6", "USB_DP_ESD")]),
    ("U_ISNS", "INA180A4 current telemetry (pinout A — verify orderable)", "Package_TO_SOT_SMD:SOT-23-5", [
        ("1", "IBUS_ADC"), ("2", "GND"), ("3", "VSYS_OR"),
        ("4", "VIN_SENSE"), ("5", "SYS_3V3")]),
    ("U_RTC", "RX8900CE DTCXO RTC (verified pinout)", "Package_SON:SON-10", [
        ("1", "SYS_3V3"), ("2", "SYS_3V3"), ("3", "SYS_3V3"),
        ("4", "RTC_FOUT"), ("5", "I2C_ENV_SCL"), ("6", "NC_T1"),
        ("7", "I2C_ENV_SDA"), ("8", "NC_T2"), ("9", "GND"),
        ("10", "RTC_INT")]),
    ("U_GNSS", "ATGM332D-6N-74 GNSS (verified pinout)", "Module:ATGM332D-6N", [
        ("3", "GNSS_1PPS"), ("10", "GND"), ("11", "GNSS_ANT"),
        ("12", "GND"), ("13", "GND"), ("20", "GNSS_TX"),
        ("21", "GNSS_RX"), ("22", "SYS_3V3"), ("23", "SENSOR_3V3"),
        ("24", "GND")]),
    ("MK1", "SPH0641LU4H-1 PDM mic (JLC substitute, verified pinout)", "Sensor_Audio:SPH0641LU4H-1", [
        ("1", "PDM_DATA"), ("2", "GND"), ("3", "GND"),
        ("4", "PDM_CLK"), ("5", "SENSOR_3V3")]),
    ("U_ENV", "SHT40-AD1B-R2 humidity/temperature (Economic respin)", "Sensor_Humidity:SHT4x", [
        ("1", "I2C_ENV_SDA"), ("2", "I2C_ENV_SCL"),
        ("3", "SYS_3V3"), ("4", "GND")]),
    ("U_BARO", "HP203B pressure QFN-8 (verified pinout)", "Sensor:HP203B", [
        ("1", "NC_BARO_INT1"), ("2", "GND"), ("3", "SYS_3V3"),
        ("4", "NC"), ("5", "I2C_ENV_SCL"), ("6", "I2C_ENV_SDA"),
        ("7", "NC_BARO_INT0"), ("8", "SYS_3V3")]),
    ("U_LIGHT", "BH1730FVC light WSOF6 (verified pinout)", "Sensor:BH1730FVC", [
        ("1", "SYS_3V3"), ("2", "LIGHT_INT"), ("3", "GND"),
        ("4", "I2C_ENV_SDA"), ("5", "SYS_3V3"), ("6", "I2C_ENV_SCL"),
        ("7", "GND")]),
    ("U_AFE1", "TLV9062 unity buffers for externally conditioned inputs", "Package_SO:SOIC-8", [
        ("1", "HYDRO_AIN"), ("2", "HYDRO_AIN"), ("3", "HYDRO_RAW"),
        ("4", "GND"), ("5", "ULTRA_RAW"), ("6", "ULTRA_AIN"),
        ("7", "ULTRA_AIN"), ("8", "SENSOR_3V3")]),
    ("J_USB", "TYPE-C-31-M-12 USB-C receptacle (JLC substitute)", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", [
        ("A1", "GND"), ("A4", "VIN_RAW"), ("A5", "CC1_RD"),
        ("A6", "USB_DP_CONN"), ("A7", "USB_DM_CONN"), ("A8", "NC_J_USB_A8"),
        ("A9", "VIN_RAW"), ("A12", "GND"), ("B1", "GND"),
        ("B4", "VIN_RAW"), ("B5", "CC2_RD"), ("B6", "USB_DP_CONN"),
        ("B7", "USB_DM_CONN"), ("B8", "NC_J_USB_B8"), ("B9", "VIN_RAW"),
        ("B12", "GND"), ("SH", "GND")]),
    ("J_SOLAR", "5V-class solar input", "Connector:Solar_2P", [
        ("1", "VIN_RAW"), ("2", "GND")]),
    ("J_BAT", "approved 1S pack + NTC", "Connector:Battery_3P", [
        ("1", "VBAT_RAW"), ("2", "BAT_VM"), ("3", "NTC_BAT")]),
    ("J_SD", "Molex 104031-0811 microSD socket", "Connector_Card:microSD", [
        ("1", "SDMMC_D2"), ("2", "SDMMC_D3"), ("3", "SDMMC_CMD"),
        ("4", "SYS_3V3"), ("5", "SDMMC_CK"), ("6", "GND"),
        ("7", "SDMMC_D0"), ("8", "SDMMC_D1"), ("9", "SD_CD"),
        ("10", "GND"), ("SH", "GND")]),
    ("J_CAM", "Amphenol F32R 24-pin camera FPC", "Connector_FFC-FPC:Amphenol_F32R-1A7H1-11024_1x24-1MP_P0.50mm_Horizontal", [
        ("1", "NC_J_CAM_1"), ("2", "GND"), ("3", "CAM_SDA"),
        ("4", "CAM_2V8"), ("5", "CAM_SCL"), ("6", "CAM_RST"),
        ("7", "CAM_VSYNC"), ("8", "GND"), ("9", "CAM_HREF"),
        ("10", "CAM_1V2"), ("11", "CAM_3V3"), ("12", "CAM_D7"),
        ("13", "CAM_XCLK"), ("14", "CAM_D6"), ("15", "GND"),
        ("16", "CAM_D5"), ("17", "CAM_PCLK"), ("18", "CAM_D4"),
        ("19", "CAM_D0"), ("20", "CAM_D3"), ("21", "CAM_D1"),
        ("22", "CAM_D2"), ("23", "NC_J_CAM_23"), ("24", "NC_J_CAM_24")]),
    ("J_HYD", "hydrophone/external ultrasonic head", "Connector:Wet_4P", [
        ("1", "HYDRO_RAW"), ("2", "ULTRA_RAW"), ("3", "SENSOR_3V3"),
        ("4", "GND")]),
    ("J_C4D", "C4D/CTD head", "Connector:Wet_6P", [
        ("1", "C4D_P"), ("2", "C4D_N"), ("3", "I2C_ENV_SDA"),
        ("4", "I2C_ENV_SCL"), ("5", "SENSOR_3V3"), ("6", "GND")]),
    ("J_PIR", "PIR sensor", "Connector:PIR_3P", [
        ("1", "SENSOR_3V3"), ("2", "GND"), ("3", "PIR_WAKE")]),
    ("J_ANT_LORA", "approved LoRa antenna path (RF solder pad on -NI module)", "RF_Connector:IPEX", [
        ("1", "LORA_RF"), ("2", "GND")]),
    ("J_S3_ANT", "2.4GHz WiFi/BT antenna path (hand-fit)", "RF_Connector:IPEX", [
        ("1", "S3_RF"), ("2", "GND")]),
    ("TP_U5", "U5 production pogo/debug", "TestPoint:Array_6", [
        ("1", "SYS_3V3"), ("2", "GND"), ("3", "SWDIO"),
        ("4", "SWCLK"), ("5", "U5_NRST"), ("6", "U5_UART_TX")]),
    ("TP_U5RX", "U5 UART receive test pad", "TestPoint:TestPoint_Pad_D1.5mm", [
        ("1", "U5_UART_RX")]),
    ("TP_PWR", "Power-path test pads", "TestPoint:Array_6", [
        ("1", "VIN_5V"), ("2", "GND"), ("3", "VBAT_RAW"),
        ("4", "VIN_SENSE"), ("5", "VSYS_OR"), ("6", "SYS_3V3")]),
    ("TP_S3", "S3 production pogo/debug", "TestPoint:Array_6", [
        ("1", "SYS_3V3"), ("2", "GND"), ("3", "S3_EN"),
        ("4", "S3_BOOT"), ("5", "S3_UART_TX"), ("6", "S3_UART_RX")]),
    ("F1", "input polyfuse 0.75A", "Fuse:PTC_1206", [
        ("1", "VIN_RAW"), ("2", "VIN_5V")]),
    ("D1", "input TVS SMAJ5.0A", "Diode_SMD:D_SMA", [
        ("1", "GND"), ("2", "VIN_RAW")]),
    ("L_PWR", "TPS63802 inductor", "Inductor_SMD:Power", [
        ("1", "SW_A"), ("2", "SW_B")]),
    ("R1", "USB CC1 Rd 5.1k", "Resistor_SMD:R_0603", [("1", "CC1_RD"), ("2", "GND")]),
    ("R2", "USB CC2 Rd 5.1k", "Resistor_SMD:R_0603", [("1", "CC2_RD"), ("2", "GND")]),
    ("R3", "CN3165 pack NTC bias 10k", "Resistor_SMD:R_0603", [("1", "VIN_5V"), ("2", "NTC_BAT")]),
    ("R4", "CN3165 ISET 2k", "Resistor_SMD:R_0603", [("1", "ISET"), ("2", "GND")]),
    ("R5", "I2C SDA pull-up 4.7k", "Resistor_SMD:R_0603", [("1", "I2C_ENV_SDA"), ("2", "SENSOR_3V3")]),
    ("R6", "I2C SCL pull-up 4.7k", "Resistor_SMD:R_0603", [("1", "I2C_ENV_SCL"), ("2", "SENSOR_3V3")]),
] + [
    (f"C{i}", "100nF 0603 decoupling", "Capacitor_SMD:C_0603",
     [("1", "SYS_3V3"), ("2", "GND")]) for i in range(1, 9)
] + [
    ("C9", "2.2uF 0805 VCAP", "Capacitor_SMD:C_0805", [("1", "VCAP"), ("2", "GND")]),
    ("C10", "100nF 0603 S3 supply", "Capacitor_SMD:C_0603", [("1", "SYS_3V3"), ("2", "GND")]),
    ("C11", "100nF 0603 S3 supply", "Capacitor_SMD:C_0603", [("1", "SYS_3V3"), ("2", "GND")]),
    ("C12", "10uF 0805 S3 bulk", "Capacitor_SMD:C_0805", [("1", "SYS_3V3"), ("2", "GND")]),
    ("C13", "100nF 0603 LoRa rail", "Capacitor_SMD:C_0603", [("1", "LORA_3V3"), ("2", "GND")]),
] + [
    (f"C{i}", "100nF 0603 sensor rail", "Capacitor_SMD:C_0603",
     [("1", "SENSOR_3V3"), ("2", "GND")]) for i in range(14, 20)
] + [
    ("C20", "10uF 0805 VIN", "Capacitor_SMD:C_0805", [("1", "VIN_5V"), ("2", "GND")]),
    ("C21", "10uF 0805 VIN", "Capacitor_SMD:C_0805", [("1", "VIN_5V"), ("2", "GND")]),
    ("C22", "22uF 0805 SYS_3V3", "Capacitor_SMD:C_0805", [("1", "SYS_3V3"), ("2", "GND")]),
    ("C23", "22uF 0805 SYS_3V3", "Capacitor_SMD:C_0805", [("1", "SYS_3V3"), ("2", "GND")]),
    ("C24", "10uF 0805 VBAT", "Capacitor_SMD:C_0805", [("1", "VBAT_RAW"), ("2", "GND")]),
    # ESP32-S3FH4R2 support network (Economic respin)
    ("Y1", "40MHz 3225 crystal ±10ppm", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", [
        ("1", "S3_XTAL_P"), ("2", "GND"), ("3", "S3_XTAL_N"), ("4", "GND")]),
    ("C25", "100nF 0603 VDD3P3", "Capacitor_SMD:C_0603", [("1", "SYS_3V3"), ("2", "GND")]),
    ("C26", "100nF 0603 VDD3P3_RTC", "Capacitor_SMD:C_0603", [("1", "SYS_3V3"), ("2", "GND")]),
    ("C27", "100nF 0603 VDD_SPI", "Capacitor_SMD:C_0603", [("1", "SYS_3V3"), ("2", "GND")]),
    ("C28", "100nF 0603 VDD3P3_CPU", "Capacitor_SMD:C_0603", [("1", "SYS_3V3"), ("2", "GND")]),
    ("C29", "100nF 0603 VDDA", "Capacitor_SMD:C_0603", [("1", "SYS_3V3"), ("2", "GND")]),
    ("C30", "100nF 0603 VDDA", "Capacitor_SMD:C_0603", [("1", "SYS_3V3"), ("2", "GND")]),
    ("C31", "10uF 0805 S3 bulk", "Capacitor_SMD:C_0805", [("1", "SYS_3V3"), ("2", "GND")]),
    ("C32", "18pF C0G 0603 XTAL load", "Capacitor_SMD:C_0603", [("1", "S3_XTAL_P"), ("2", "GND")]),
    ("C33", "18pF C0G 0603 XTAL load", "Capacitor_SMD:C_0603", [("1", "S3_XTAL_N"), ("2", "GND")]),
    ("C34", "1uF 0603 CHIP_PU delay", "Capacitor_SMD:C_0603", [("1", "S3_EN"), ("2", "GND")]),
    ("R7", "CHIP_PU pull-up 10k", "Resistor_SMD:R_0603", [("1", "SYS_3V3"), ("2", "S3_EN")]),
    ("R8", "GPIO0 boot pull-up 10k", "Resistor_SMD:R_0603", [("1", "SYS_3V3"), ("2", "S3_BOOT")]),
    ("R9", "GPIO45 VDD_SPI strap pull-down 10k", "Resistor_SMD:R_0603", [("1", "S3_STRAP45"), ("2", "GND")]),
    ("R10", "GPIO46 boot-mode strap pull-down 10k", "Resistor_SMD:R_0603", [("1", "S3_STRAP46"), ("2", "GND")]),
    ("R11", "LNA_IN series 0R (RF match TBD at bring-up)", "Resistor_SMD:R_0603", [("1", "S3_RF_IN"), ("2", "S3_RF")]),
    ("R12", "TPS63802 FB high 560k", "Resistor_SMD:R_0603", [("1", "SYS_3V3"), ("2", "PWR_FB")]),
    ("R13", "TPS63802 FB low 100k", "Resistor_SMD:R_0603", [("1", "PWR_FB"), ("2", "GND")]),
    ("R14", "input shunt 20mR 0805", "Resistor_SMD:R_0805", [("1", "VSYS_OR"), ("2", "VIN_SENSE")]),
    ("R15", "CN3165 CHG_STAT pull-up 100k", "Resistor_SMD:R_0603", [("1", "CHG_STAT"), ("2", "SYS_3V3")]),
    ("R16", "XB8089 VDD filter 1k", "Resistor_SMD:R_0603", [("1", "VBAT_RAW"), ("2", "VBAT_SNS")]),
    ("R25", "USB D+ series 33R", "Resistor_SMD:R_0603", [("1", "USB_DP_ESD"), ("2", "USB_DP")]),
    ("R26", "USB D- series 33R", "Resistor_SMD:R_0603", [("1", "USB_DM_ESD"), ("2", "USB_DM")]),
    ("R27", "SD CMD pull-up 47k", "Resistor_SMD:R_0603", [("1", "SDMMC_CMD"), ("2", "SYS_3V3")]),
    ("R28", "SD DAT0 pull-up 47k", "Resistor_SMD:R_0603", [("1", "SDMMC_D0"), ("2", "SYS_3V3")]),
    ("R29", "SD DAT1 pull-up 47k", "Resistor_SMD:R_0603", [("1", "SDMMC_D1"), ("2", "SYS_3V3")]),
    ("R30", "SD DAT2 pull-up 47k", "Resistor_SMD:R_0603", [("1", "SDMMC_D2"), ("2", "SYS_3V3")]),
    ("R31", "SD DAT3 pull-up 47k", "Resistor_SMD:R_0603", [("1", "SDMMC_D3"), ("2", "SYS_3V3")]),
    ("R32", "SD card-detect pull-up 47k", "Resistor_SMD:R_0603", [("1", "SD_CD"), ("2", "SYS_3V3")]),
    ("R33", "TPS63802 PWR_PG pull-up 100k", "Resistor_SMD:R_0603", [("1", "PWR_PG"), ("2", "SYS_3V3")]),
    ("R34", "BH1730 LIGHT_INT pull-up 100k", "Resistor_SMD:R_0603", [("1", "LIGHT_INT"), ("2", "SYS_3V3")]),
    ("R35", "RX8900 RTC_INT pull-up 100k", "Resistor_SMD:R_0603", [("1", "RTC_INT"), ("2", "SYS_3V3")]),
    ("R36", "Camera SCCB SDA pull-up 4.7k", "Resistor_SMD:R_0603", [("1", "CAM_SDA"), ("2", "CAM_3V3")]),
    ("R37", "Camera SCCB SCL pull-up 4.7k", "Resistor_SMD:R_0603", [("1", "CAM_SCL"), ("2", "CAM_3V3")]),
    ("C37", "1uF camera 2.8V input", "Capacitor_SMD:C_0603", [("1", "CAM_3V3"), ("2", "GND")]),
    ("C38", "1uF camera 2.8V output", "Capacitor_SMD:C_0603", [("1", "CAM_2V8"), ("2", "GND")]),
    ("C39", "1uF camera 1.2V input", "Capacitor_SMD:C_0603", [("1", "CAM_3V3"), ("2", "GND")]),
    ("C40", "1uF camera 1.2V output", "Capacitor_SMD:C_0603", [("1", "CAM_1V2"), ("2", "GND")]),
    ("C41", "100nF USBLC6 VBUS bypass", "Capacitor_SMD:C_0603", [("1", "VIN_RAW"), ("2", "GND")]),
    ("C42", "DNP S3 RF tuning capacitor", "Capacitor_SMD:C_0603", [("1", "S3_RF_IN"), ("2", "GND")]),
    ("C43", "DNP S3 RF tuning capacitor", "Capacitor_SMD:C_0603", [("1", "S3_RF"), ("2", "GND")]),
    ("FID1", "FID", "Fiducial:Fiducial_1mm_Mask2mm", []),
    ("FID2", "FID", "Fiducial:Fiducial_1mm_Mask2mm", []),
    ("FID3", "FID", "Fiducial:Fiducial_1mm_Mask2mm", []),
    ("R17", "SENSOR_PWR_EN pull-down 100k", "Resistor_SMD:R_0603", [("1", "SENSOR_PWR_EN"), ("2", "GND")]),
    ("R18", "LORA_PWR_EN pull-down 100k", "Resistor_SMD:R_0603", [("1", "LORA_PWR_EN"), ("2", "GND")]),
    ("R19", "CAM_PWR_EN pull-down 100k", "Resistor_SMD:R_0603", [("1", "CAM_PWR_EN"), ("2", "GND")]),
    ("R20", "camera RESET pull-up 10k", "Resistor_SMD:R_0603", [("1", "CAM_RST"), ("2", "CAM_3V3")]),
    ("R21", "RAK RST pull-up 10k", "Resistor_SMD:R_0603", [("1", "RAK_RST"), ("2", "LORA_3V3")]),
    ("R22", "RAK BOOT pull-down 10k", "Resistor_SMD:R_0603", [("1", "RAK_BOOT"), ("2", "GND")]),
    ("R23", "VBAT divider high 100k", "Resistor_SMD:R_0603", [("1", "VBAT_RAW"), ("2", "VBAT_ADC")]),
    ("R24", "VBAT divider low 100k", "Resistor_SMD:R_0603", [("1", "VBAT_ADC"), ("2", "GND")]),
    ("C35", "100nF 0603 XB8089 VDD filter", "Capacitor_SMD:C_0603", [("1", "VBAT_SNS"), ("2", "GND")]),
    ("C36", "100nF 0603 camera rail", "Capacitor_SMD:C_0603", [("1", "CAM_3V3"), ("2", "GND")]),
    ("J_ANT_GNSS", "GNSS passive antenna IPEX", "RF_Connector:IPEX", [
        ("1", "GNSS_ANT"), ("2", "GND")]),
    ("H1", "M2.5 NPTH", "MountingHole:MountingHole_2.7mm", []),
    ("H2", "M2.5 NPTH", "MountingHole:MountingHole_2.7mm", []),
    ("H3", "M2.5 NPTH", "MountingHole:MountingHole_2.7mm", []),
    ("H4", "M2.5 NPTH", "MountingHole:MountingHole_2.7mm", []),
]

P = 2.54
BW = 34 * P
HDR = ('(kicad_sch (version 20250114) (generator "gen_v3_sch")\n'
       '\t(generator_version "9.0")\n\t(uuid "%s")\n\t(paper "A3")\n'
       '\t(title_block (title "EcoCell v3.2 electrical connectivity") (company "living-resources") (rev "3.2"))\n'
       '\t(lib_symbols\n' % SHEET_UUID)


EXTRA_NC_PINS = {
    "U5": ("NC_U5", [
        1, 2, 3, 4, 5, 7, 10, 11, 12, 13, 14, 15, 18, 19, 20, 21, 22,
        23, 24, 49, 50, 53, 54, 55, 56, 57, 58, 59, 64, 65, 66, 67, 68,
        74, 75, 76, 79, 80, 81, 82, 85, 86, 87, 88, 89, 90, 91, 96, 97,
        114, 115, 117, 118, 119, 122, 123, 124, 125, 126, 127, 128, 129,
        132, 133, 134, 135, 137, 141, 142,
    ]),
    "U9": ("NC_U_LORA", [
        3, 6, 7, 8, 9, 10, 13, 14, 15, 16, 19, 20, 25, 26, 27, 29, 30,
        31, 32,
    ]),
    "U_GNSS": ("NC_U_GNSS", [1, 2, 4, 5, 6, 7, 8, 9, 14, 15, 16, 17, 18, 19]),
}


def box_symbol(ref, value, fp, pins, in_bom=True):
    n = len(pins); half = (n + 1) // 2
    h = max(half, n - half) * P * 2 + P * 4; top = h / 2
    stem = re.sub(r'[^A-Za-z0-9_]', '_', ref)
    fp = FOOTPRINT_MAP.get(fp, fp)
    bom = "yes" if in_bom else "no"
    s = [f'\t\t(symbol "gen:{stem}" (pin_numbers (hide yes)) (pin_names (offset 0.508) (hide yes)) (exclude_from_sim no) (in_bom {bom}) (on_board yes)']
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


body = [HDR]; instances = []; labels = []; library_symbols = []
cols, gap_x, gap_y = 5, 80 * P, 60 * P
for i, (ref, value, fp, pins) in enumerate(COMPS):
    legacy_ref = ref
    ref = REFERENCE_MAP.get(ref, ref)
    fp = FOOTPRINT_MAP.get(fp, fp)
    excluded_from_bom = legacy_ref in {
        "C42", "C43", "TP_U5RX", "FID1", "FID2", "FID3",
        "H1", "H2", "H3", "H4",
    }
    if legacy_ref in EXTRA_NC_PINS:
        prefix, extra_pads = EXTRA_NC_PINS[legacy_ref]
        present = {pn for pn, _ in pins}
        pins = list(pins) + [
            (str(pn), f"{prefix}_{pn}")
            for pn in extra_pads if str(pn) not in present
        ]
    sym, pins, half, top = box_symbol(
        ref, value, fp, pins, in_bom=not excluded_from_bom)
    body.append(sym)
    stem = re.sub(r'[^A-Za-z0-9_]', '_', ref)
    library_symbols.append(sym.replace(
        f'"gen:{stem}"', f'"{stem}"', 1))
    cx = 40 * P + (i % cols) * gap_x; cy = 40 * P + (i // cols) * gap_y
    stem = re.sub(r'[^A-Za-z0-9_]', '_', ref); lib_id = 'gen:' + stem
    is_dnp = legacy_ref in {"C42", "C43"}
    bom = "no" if excluded_from_bom else "yes"
    inst = [f'\t(symbol (lib_id "{lib_id}") (at {cx:g} {cy:g} 0) (unit 1) (exclude_from_sim no) (in_bom {bom}) (on_board yes) (dnp {"yes" if is_dnp else "no"})']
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
        if net == "NC" or net.startswith("NC_"):
            labels.append(f'\t(no_connect (at {px:g} {py:g}) (uuid "{U.uuid4()}"))')
        else:
            labels.append(
                f'\t(global_label "{net}" (shape bidirectional) '
                f'(at {px:g} {py:g} {rot}) (fields_autoplaced yes) '
                f'(effects (font (size 1.0 1.0)) '
                f'(justify {"right" if left else "left"} bottom)) '
                f'(uuid "{U.uuid4()}"))')
body.append('\t)')
out = '\n'.join(body) + '\n' + '\n'.join(instances) + '\n' + '\n'.join(labels) + '\n\t(sheet_instances (path "/" (page "1")))\n)\n'
os.makedirs(OUT_DIR, exist_ok=True)
open(OUT, 'w').write(out)
sym_lib = ('(kicad_symbol_lib (version 20250114) '
           '(generator "gen_v3_sch")\n' +
           '\n'.join(library_symbols) + '\n)\n')
open(SYM_OUT, 'w').write(sym_lib)
open(SYM_LIB_TABLE, 'w').write(
    '(sym_lib_table (version 7)\n'
    '  (lib (name "gen") (type "KiCad") '
    '(uri "${KIPRJMOD}/gen.kicad_sym") (options "") '
    '(descr "Generated EcoCell symbols"))\n'
    ')\n')
open(FP_LIB_TABLE, 'w').write(
    '(fp_lib_table (version 7)\n'
    '  (lib (name "EcoCell") (type "KiCad") '
    '(uri "${KIPRJMOD}/../lib.pretty") (options "") '
    '(descr "EcoCell project footprints"))\n'
    ')\n')
print('wrote', OUT, len(COMPS), 'components')
print('wrote', SYM_OUT, len(library_symbols), 'symbols')
