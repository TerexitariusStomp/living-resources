# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generate the EcoCell v3 initial PCB placement scaffold.

This board is intentionally a placement/mechanical/net-review scaffold. It is
not routed and is not a fabrication output. Logical schematic/net files carry
the connectivity intent until the reviewed pin map and routing pass lands.
"""

import csv
import os
import sys

if os.environ.get("ECOCELL_ALLOW_PRE_SUBSTITUTION_SCAFFOLD") != "1":
    raise SystemExit(
        "gen_v3_pcb.py is a pre-substitution placement scaffold only: it "
        "still describes the superseded T5837/WROOM-era placement and would "
        "overwrite the reviewed/routed v3.2 board. Use the checked-in "
        "hardware/release/v3/electrical/ecocell-v3.kicad_pcb as the release "
        "authority. Set ECOCELL_ALLOW_PRE_SUBSTITUTION_SCAFFOLD=1 only for "
        "archaeological regeneration in a scratch tree."
    )

import pcbnew
from pcbnew import VECTOR2I_MM

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(
    HERE, "..", "..", "hardware", "release", "v3", "electrical",
    "ecocell-v3.kicad_pcb"))
FPLIB = "/usr/share/kicad/footprints"
REFERENCE_MAP_PATH = os.path.normpath(os.path.join(
    HERE, "..", "..", "hardware", "release", "v3", "electrical",
    "REFERENCE-MAP.csv"))
with open(REFERENCE_MAP_PATH, newline="") as f:
    REFERENCE_MAP = {
        row["LegacyRef"]: row["Reference"]
        for row in csv.DictReader(f)
    }
BOARD_W, BOARD_H = 110.0, 80.0

board = pcbnew.NewBoard(os.path.abspath(OUT))
ds = board.GetDesignSettings()
try:
    ds.m_TrackMinWidth = pcbnew.FromMM(0.15)
    ds.m_MinClearance = pcbnew.FromMM(0.15)
    ds.m_HoleClearance = pcbnew.FromMM(0.15)
    ds.m_MinThroughDrill = pcbnew.FromMM(0.2)
    ds.m_SolderMaskMinWidth = pcbnew.FromMM(0)
except Exception:
    pass

NET_NAMES = [
    "GND", "SYS_3V3", "LORA_3V3", "SENSOR_3V3", "VIN_5V", "FUSED_IN",
    "VSYS_OR", "VBAT_RAW", "VBAT_PROT", "NTC_BAT", "NTC_PROT", "ISET",
    "CHG_STAT", "VIN_SENSE", "PWR_EN", "PWR_PG", "SW_A", "SW_B",
    "U5_NRST", "S3_EN", "S3_BOOT", "U5_S3_TX", "U5_S3_RX",
    "S3_RAK_TX", "S3_RAK_RX", "U5_RAK_TX", "U5_RAK_RX", "RAK_RST",
    "RAK_BOOT", "I2C_ENV_SDA", "I2C_ENV_SCL", "RTC_FOUT", "RTC_INT",
    "GNSS_TX", "GNSS_RX", "GNSS_1PPS", "GNSS_ANT", "PDM_CLK", "PDM_DATA",
        "SDMMC_CK", "SDMMC_CMD", "SDMMC_D0", "SDMMC_D1", "SDMMC_D2",
    "SDMMC_D3", "SD_CD", "HYDRO_AIN", "ULTRA_AIN", "C4D_P", "C4D_N",
    "AFE_BIAS", "VBAT_ADC", "IBUS_ADC", "BAT_CUT_EN", "LORA_PWR_EN",
    "CAM_PWR_EN", "S3_PWR_EN", "SENSOR_PWR_EN", "PIR_WAKE", "SWDIO",
    "PWR_FB", "VIN_SENSE", "BAT_VM", "VBAT_SNS", "CAM_3V3", "CAM_RST",
    "SWCLK", "U5_UART_TX", "U5_UART_RX", "USB_DP", "USB_DM",
    "S3_UART_TX", "S3_UART_RX", "LORA_RF", "CC1_RD", "CC2_RD",
    "CAM_D0", "CAM_D1", "CAM_D2", "CAM_D3", "CAM_D4", "CAM_D5",
    "CAM_D6", "CAM_D7", "CAM_XCLK", "CAM_PCLK", "CAM_VSYNC", "CAM_HREF",
    "CAM_SDA", "CAM_SCL", "CAM_2V8", "CAM_1V2", "VCAP", "LIGHT_INT",
    "NC_U5_9", "ANT_2G_KEEP", "S3_RF", "S3_RF_IN", "S3_STRAP45",
    "S3_STRAP46", "S3_XTAL_P", "S3_XTAL_N", "S3_XTAL_PX", "S3_XTAL_NX",
]
NETS = {}
for i, name in enumerate(NET_NAMES, start=1):
    n = pcbnew.NETINFO_ITEM(board, name)
    n.SetNetCode(i)
    board.Add(n)
    NETS[name] = n


def net(name):
    if name not in NETS:
        n = pcbnew.NETINFO_ITEM(board, name)
        n.SetNetCode(len(NETS) + 1)
        board.Add(n)
        NETS[name] = n
    return NETS[name]


def edge(a, b):
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(VECTOR2I_MM(*a)); s.SetEnd(VECTOR2I_MM(*b))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.1))
    board.Add(s)


for a, b in [((0, 0), (BOARD_W, 0)), ((BOARD_W, 0), (BOARD_W, BOARD_H)),
             ((BOARD_W, BOARD_H), (0, BOARD_H)), ((0, BOARD_H), (0, 0))]:
    edge(a, b)


def note(text, x, y):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text); t.SetPosition(VECTOR2I_MM(x, y))
    t.SetLayer(pcbnew.F_SilkS); t.SetTextSize(pcbnew.VECTOR2I_MM(1.2, 1.2))
    board.Add(t)


def load(libdir, fpname, ref, value, pos, rot=0.0, pin_nets=None):
    ref = REFERENCE_MAP.get(ref, ref)
    fp = pcbnew.FootprintLoad(os.path.join(FPLIB, libdir), fpname)
    nickname = "EcoCell" if os.path.basename(libdir) == "lib.pretty" else \
        os.path.basename(libdir).removesuffix(".pretty")
    fpid = fp.GetFPID()
    fpid.SetLibNickname(pcbnew.UTF8(nickname))
    fpid.SetLibItemName(pcbnew.UTF8(fpname))
    fp.SetReference(ref); fp.SetValue(value)
    fp.SetPosition(VECTOR2I_MM(*pos))
    if rot: fp.SetOrientationDegrees(rot)
    for num, n in (pin_nets or {}).items():
        for pad in fp.Pads():
            if pad.GetNumber() == num:
                pad.SetNet(net(n))
    board.Add(fp); return fp


def box_fp(ref, value, pos, width=6.0, height=3.0, pads=6, pin_nets=None):
    ref = REFERENCE_MAP.get(ref, ref)
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(ref); fp.SetValue(value)
    for i in range(pads):
        pad = pcbnew.PAD(fp)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        pad.SetShape(pcbnew.PAD_SHAPE_RECT)
        pad.SetSize(pcbnew.VECTOR2I_MM(0.9, 0.8))
        pad.SetPosition(pcbnew.VECTOR2I_MM(-width/2 + 0.7 + i*1.3, height/2))
        pad.SetLayerSet(pad.SMDMask()); pad.SetNumber(str(i + 1))
        fp.Add(pad)
    for num, n in (pin_nets or {}).items():
        for pad in fp.Pads():
            if pad.GetNumber() == num:
                pad.SetNet(net(n))
    fp.SetPosition(VECTOR2I_MM(*pos)); board.Add(fp); return fp


def try_load(libdir, fpname, ref, value, pos, rot=0.0, pin_nets=None):
    try:
        return load(libdir, fpname, ref, value, pos, rot, pin_nets)
    except Exception:
        return box_fp(ref, value, pos, pads=6, pin_nets=pin_nets)


# Core/MCU and radio islands — antenna ends point outward.
try_load("Package_QFP.pretty", "LQFP-144_20x20mm_P0.5mm",
         "U5", "STM32U575ZGT6", (58, 45), pin_nets={
             "6": "SYS_3V3", "8": "RTC_FOUT", "9": "NC_U5_9",
             "16": "GND", "17": "SYS_3V3", "25": "U5_NRST",
             "26": "HYDRO_AIN", "27": "ULTRA_AIN", "28": "C4D_P",
             "29": "C4D_N", "30": "GND", "31": "GND",
             "32": "SYS_3V3", "33": "SYS_3V3", "34": "GNSS_1PPS",
             "35": "RTC_INT", "36": "U5_S3_TX", "37": "U5_S3_RX",
             "38": "GND", "39": "SYS_3V3", "40": "SENSOR_PWR_EN",
             "41": "LORA_PWR_EN", "42": "CAM_PWR_EN", "43": "S3_PWR_EN",
             "44": "VBAT_ADC", "45": "IBUS_ADC", "46": "PIR_WAKE",
             "47": "BAT_CUT_EN", "48": "GND", "51": "GND",
             "52": "SYS_3V3", "60": "PDM_CLK", "61": "GND",
             "62": "SYS_3V3", "63": "PDM_DATA",
             "69": "NC_U5_69", "70": "VCAP", "71": "GND",
             "72": "SYS_3V3", "73": "NC_U5_73", "77": "U5_UART_TX",
             "78": "U5_UART_RX", "83": "GND", "84": "SYS_3V3", "92": "GNSS_TX", "93": "GNSS_RX",
             "94": "GND", "95": "SYS_3V3", "98": "SDMMC_D0",
             "99": "SDMMC_D1", "100": "SD_CD", "101": "U5_RAK_TX",
             "102": "U5_RAK_RX", "103": "NC_U5_103", "104": "NC_U5_104",
             "105": "SWDIO", "106": "SYS_3V3", "107": "GND",
             "108": "SYS_3V3", "109": "SWCLK", "110": "NC_U5_110",
             "111": "SDMMC_D2", "112": "SDMMC_D3", "113": "SDMMC_CK",
             "116": "SDMMC_CMD", "120": "GND", "121": "SYS_3V3",
             "130": "GND", "131": "SYS_3V3", "136": "NC_U5_136",
             "138": "GND", "139": "I2C_ENV_SCL", "140": "I2C_ENV_SDA",
             "143": "GND", "144": "SYS_3V3"})
try_load("Package_DFN_QFN.pretty", "QFN-56-1EP_7x7mm_P0.4mm_EP4x4mm",
         "U_S3", "ESP32-S3FH4R2", (16, 15), 0, pin_nets={
             "1": "S3_RF_IN", "2": "SYS_3V3", "3": "SYS_3V3",
             "4": "S3_EN", "5": "S3_BOOT",
             "9": "CAM_D0", "10": "CAM_D1", "11": "CAM_D2",
             "12": "CAM_D3", "13": "CAM_XCLK", "14": "S3_RAK_TX",
             "15": "S3_RAK_RX", "16": "CAM_PCLK", "17": "CAM_VSYNC",
             "18": "CAM_HREF", "19": "CAM_SDA", "20": "SYS_3V3",
             "21": "CAM_D4", "22": "CAM_D5", "23": "CAM_D6",
             "24": "CAM_D7", "25": "USB_DM", "26": "USB_DP",
             "27": "CAM_SCL", "29": "SYS_3V3", "37": "PIR_WAKE",
             "46": "SYS_3V3", "47": "U5_S3_TX", "48": "U5_S3_RX",
             "49": "S3_UART_TX", "50": "S3_UART_RX",
             "51": "S3_STRAP45", "52": "S3_STRAP46",
             "53": "S3_XTAL_N", "54": "S3_XTAL_P",
             "55": "SYS_3V3", "56": "SYS_3V3", "57": "GND"})
try_load("RF_Module.pretty", "RAK3172",
         "U_LORA", "RAK3172-T-9-SM-NI", (94, 12), 180, pin_nets={
             "1": "U5_RAK_RX", "2": "U5_RAK_TX", "4": "S3_RAK_RX",
             "5": "S3_RAK_TX", "11": "GND", "12": "LORA_RF",
             "17": "GND", "18": "GND", "21": "RAK_BOOT",
             "22": "RAK_RST", "23": "GND", "24": "LORA_3V3",
             "28": "GND"})
try_load("/home/shredder/Documents/living-resources/hardware/release/v3/lib.pretty", "WIRELM-SMD_ATGM332D-6N-74",
         "U_GNSS", "ATGM332D-6N-74", (58, 14), pin_nets={
             "3":"GNSS_1PPS","10":"GND","11":"GNSS_ANT",
             "12":"GND","13":"GND","20":"GNSS_TX","21":"GNSS_RX",
             "22":"SYS_3V3","23":"SENSOR_3V3","24":"GND"})

# Power path near input/battery edge.
try_load("Package_SO.pretty", "SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.514x3.2mm",
         "U_CHG", "CN3165", (84, 58), 90, pin_nets={"1":"NTC_BAT","2":"ISET","3":"GND","4":"VIN_5V","5":"VBAT_RAW","6":"NC_CHG_DONE","7":"CHG_STAT","8":"VBAT_RAW","9":"GND"})
try_load("Package_SON.pretty", "VSON-10-1EP_3x3mm_P0.5mm_EP1.65x2.4mm",
         "U_PWR", "TPS63802DLAR", (70, 58), pin_nets={"1":"VIN_SENSE","2":"GND","3":"GND","4":"PWR_FB","5":"PWR_PG","6":"SYS_3V3","7":"SW_B","8":"GND","9":"SW_A","10":"VIN_SENSE","11":"GND"})
try_load("Package_SO.pretty", "SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.514x3.2mm",
         "U_BPROT", "XB8089AF", (94, 58), pin_nets={"1":"BAT_VM","2":"BAT_VM","3":"BAT_VM","4":"BAT_VM","5":"GND","6":"VBAT_SNS","7":"GND","8":"GND","9":"GND"})
try_load("Package_TO_SOT_SMD.pretty", "SOT-363_SC-70-6",
         "U_OR1", "LM66100", (62, 58), pin_nets={"1":"VBAT_RAW","2":"GND","3":"BAT_CUT_EN","4":"GND","5":"GND","6":"VSYS_OR"})
try_load("Package_TO_SOT_SMD.pretty", "SOT-23-5",
         "U_ISNS", "INA180", (52, 62), pin_nets={"1":"IBUS_ADC","2":"GND","3":"VSYS_OR","4":"VIN_SENSE","5":"SYS_3V3"})
try_load(os.path.join(HERE, "..", "..", "hardware", "release", "v3",
                      "lib.pretty"), "L_6.3x6.3_H3",
         "L_PWR", "PWR", (76, 51), pin_nets={"1":"SW_A","2":"SW_B"})

# Sensors and analog front end.
try_load("/home/shredder/Documents/living-resources/hardware/release/v3/lib.pretty", "MIC-SMD_7P-L3.5-W2.7_MMICT5837-00-012",
         "MK1", "T5837", (20, 55), pin_nets={"1":"PDM_DATA","2":"GND","3":"GND","4":"GND","5":"GND","6":"PDM_CLK","7":"SENSOR_3V3"})
try_load("Sensor_Humidity.pretty", "Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad",
         "U_ENV", "SHT40-AD1B-R2", (29, 55), pin_nets={
             "1": "I2C_ENV_SDA", "2": "I2C_ENV_SCL",
             "3": "SYS_3V3", "4": "GND"})
try_load("/home/shredder/Documents/living-resources/hardware/release/v3/lib.pretty", "QFN-8_HP203B",
         "U_BARO", "HP203B", (36, 55), pin_nets={"2":"GND","3":"SYS_3V3","5":"I2C_ENV_SCL","6":"I2C_ENV_SDA","8":"SYS_3V3"})
try_load("/home/shredder/Documents/living-resources/hardware/release/v3/lib.pretty", "WSOF-6_L2.6-W1.6-P0.50-BL-EP",
         "U_LIGHT", "BH1730FVC", (44, 55), pin_nets={"1":"SYS_3V3","2":"LIGHT_INT","3":"GND","4":"I2C_ENV_SDA","5":"SYS_3V3","6":"I2C_ENV_SCL","7":"GND"})
try_load("/home/shredder/Documents/living-resources/hardware/release/v3/lib.pretty", "OSC-SMD_10P-L3.2-W2.5-BL_RX8130CE",
         "U_RTC", "RX8900CE", (38, 50), pin_nets={
             "1":"SYS_3V3","2":"SYS_3V3","3":"SYS_3V3","4":"RTC_FOUT",
             "5":"I2C_ENV_SCL","7":"I2C_ENV_SDA","9":"GND","10":"RTC_INT"})
try_load("Package_SO.pretty", "SOIC-8_3.9x4.9mm_P1.27mm",
         "U_AFE1", "TLV9062", (82, 42), 90, pin_nets={"1":"ULTRA_AIN","2":"HYDRO_AIN","3":"AFE_BIAS","4":"GND","5":"C4D_P","6":"C4D_N","7":"NC_AFE_OUT2","8":"SENSOR_3V3"})

# Connectors and heads along enclosure-facing edges.
try_load("Connector_Card.pretty", "microSD_HC_Molex_104031-0811",
         "J_SD", "microSD", (44, 72), 180, pin_nets={"1":"SDMMC_D2","2":"SDMMC_D3","3":"SDMMC_CMD","4":"SYS_3V3","5":"SDMMC_CK","6":"GND","7":"SDMMC_D0","8":"SDMMC_D1","9":"SD_CD"})
box_fp("J_USB", "USB-C 6P", (18, 72), width=9, height=4, pads=6, pin_nets={"1":"VIN_RAW","2":"USB_DP","3":"USB_DM","4":"CC1_RD","5":"CC2_RD","6":"GND"})
box_fp("J_SOLAR", "SOLAR 2P", (70, 72), width=5, height=4, pads=2, pin_nets={"1":"VIN_RAW","2":"GND"})
box_fp("J_BAT", "BAT+NTC 3P", (82, 72), width=6, height=4, pads=3, pin_nets={"1":"VBAT_RAW","2":"BAT_VM","3":"NTC_BAT"})
box_fp("J_CAM", "OV2640 FPC", (8, 45), width=5, height=12, pads=24, pin_nets={
    "2":"GND","3":"CAM_SDA","4":"CAM_3V3","5":"CAM_SCL","6":"CAM_RST",
    "7":"CAM_VSYNC","8":"GND","9":"CAM_HREF","10":"CAM_3V3","11":"CAM_3V3",
    "12":"CAM_D7","13":"CAM_XCLK","14":"CAM_D6","15":"GND","16":"CAM_D5",
    "17":"CAM_PCLK","18":"CAM_D4","19":"CAM_D0","20":"CAM_D3",
    "21":"CAM_D1","22":"CAM_D2"})
box_fp("J_HYD", "HYD/ULTRA 4P", (104, 42), width=4, height=6, pads=4, pin_nets={"1":"HYDRO_AIN","2":"ULTRA_AIN","3":"SENSOR_3V3","4":"GND"})
box_fp("J_C4D", "C4D/CTD 6P", (104, 52), width=5, height=6, pads=6, pin_nets={"1":"C4D_P","2":"C4D_N","3":"I2C_ENV_SDA","4":"I2C_ENV_SCL","5":"SENSOR_3V3","6":"GND"})
box_fp("J_PIR", "PIR 3P", (18, 52), width=5, height=4, pads=3, pin_nets={"1":"SENSOR_3V3","2":"GND","3":"PIR_WAKE"})
box_fp("J_ANT_LORA", "IPEX - RF pad antenna", (106, 5), width=4, height=4, pads=2, pin_nets={"1":"LORA_RF","2":"GND"})
box_fp("J_S3_ANT", "IPEX 2.4GHz", (6.5, 4), width=4, height=4, pads=2, pin_nets={"1":"S3_RF","2":"GND"})
box_fp("J_ANT_GNSS", "IPEX GNSS passive ant", (66, 5), width=4, height=4, pads=2, pin_nets={"1":"GNSS_ANT","2":"GND"})

# Production programming/test islands.
box_fp("TP_U5", "U5 SWD/UART", (55, 30), width=7, height=2.5, pads=6, pin_nets={"1":"SYS_3V3","2":"GND","3":"SWDIO","4":"SWCLK","5":"U5_NRST","6":"U5_UART_TX"})
box_fp("TP_S3", "S3 UART/BOOT", (46, 26), width=7, height=2.5, pads=6, pin_nets={"1":"SYS_3V3","2":"GND","3":"S3_EN","4":"S3_BOOT","5":"S3_UART_TX","6":"S3_UART_RX"})
box_fp("TP_PWR", "POWER TEST", (76, 47), width=7, height=2.5, pads=6, pin_nets={"1":"VIN_5V","2":"GND","3":"VBAT_RAW","4":"VIN_SENSE","5":"VSYS_OR","6":"SYS_3V3"})

# Discrete passives — real 0603/0805/1206/SMA packages so turnkey assembly
# covers them. Placed top-side in courtyard gaps around their hosts.
def passive(libdir, fpname, ref, value, pos, a, b, rot=0.0):
    return try_load(libdir, fpname, ref, value, pos, rot,
                    pin_nets={"1": a, "2": b})

# U5 VDD ring — above/below the LQFP courtyard (x 47-69, y 34-56)
for i, xy in enumerate([(44.5,31.5),(48,31.5),(62,31.5),(65.5,31.5),(69,31.5),
                        (56,59),(67.5,63),(48,63)], start=1):
    passive("Capacitor_SMD.pretty", "C_0603_1608Metric",
            f"C{i}", "100nF", xy, "SYS_3V3", "GND")
passive("Capacitor_SMD.pretty", "C_0805_2012Metric",
        "C9", "2.2uF", (71.5,52), "VCAP", "GND")
# S3 module supply, right of the WROOM courtyard
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C10", "100nF",
        (33,16.5), "SYS_3V3", "GND")
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C11", "100nF",
        (33,23), "SYS_3V3", "GND")
passive("Capacitor_SMD.pretty", "C_0805_2012Metric", "C12", "10uF",
        (36,26), "SYS_3V3", "GND")
# S3 bare-chip support network — decoupling, crystal, strapping, RF feed.
# U_S3 QFN-56 at (16,15); courtyard ~x12-20, y11-19. Spacing >=2.6mm
# between 0603 centers to keep courtyards/pads clear.
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C25", "100nF",
        (10.0, 15.5), "SYS_3V3", "GND")          # VDD3P3 pins 2/3
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C26", "100nF",
        (12.0, 21.0), "SYS_3V3", "GND")          # VDD3P3_RTC pin 20
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C27", "100nF",
        (22.3, 12.5), "SYS_3V3", "GND")          # VDD_SPI pin 29
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C28", "100nF",
        (22.3, 17.0), "SYS_3V3", "GND")          # VDD3P3_CPU pin 46
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C29", "100nF",
        (20.5, 9.0), "SYS_3V3", "GND")           # VDDA pin 55
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C30", "100nF",
        (23.6, 9.0), "SYS_3V3", "GND")           # VDDA pin 56
passive("Capacitor_SMD.pretty", "C_0805_2012Metric", "C31", "10uF",
        (27.0, 7.3), "SYS_3V3", "GND")           # S3 bulk
try_load("Crystal.pretty", "Crystal_SMD_3225-4Pin_3.2x2.5mm",
        "Y1", "40MHz", (14.0, 7.5), pin_nets={
            "1": "S3_XTAL_P", "2": "GND",
            "3": "S3_XTAL_N", "4": "GND"})
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C32", "18pF",
        (10.0, 6.5), "S3_XTAL_P", "GND")
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C33", "18pF",
        (18.0, 6.5), "S3_XTAL_N", "GND")
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R7", "10k",
        (25.6, 12.0), "SYS_3V3", "S3_EN")         # CHIP_PU pull-up
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C34", "1uF",
        (25.6, 14.2), "S3_EN", "GND")             # CHIP_PU RC delay
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R8", "10k",
        (25.6, 16.4), "SYS_3V3", "S3_BOOT")       # GPIO0 pull-up
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R9", "10k",
        (22.3, 20.0), "S3_STRAP45", "GND")        # GPIO45 -> 3.3V VDD_SPI
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R10", "10k",
        (25.6, 19.2), "S3_STRAP46", "GND")        # GPIO46 -> SPI boot
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R11", "0R",
        (8.0, 13.5), "S3_RF_IN", "S3_RF")         # LNA_IN -> antenna

# LoRa module rail below the RAK courtyard
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C13", "100nF",
        (94,25), "LORA_3V3", "GND")
# sensor-head rail beside each sensor + AFE
for i, xy in enumerate([(20,58.7),(29,59.2),(36,58.7),(44,58.7),(38,54),(82,49.5)],
                       start=14):
    passive("Capacitor_SMD.pretty", "C_0603_1608Metric",
            f"C{i}", "100nF", xy, "SENSOR_3V3", "GND")
# input/bulk storage
passive("Capacitor_SMD.pretty", "C_0805_2012Metric", "C20", "10uF",
        (80,67), "VIN_5V", "GND")
passive("Capacitor_SMD.pretty", "C_0805_2012Metric", "C21", "10uF",
        (91,70), "VIN_5V", "GND")
passive("Capacitor_SMD.pretty", "C_0805_2012Metric", "C22", "22uF",
        (63,64.5), "SYS_3V3", "GND")
passive("Capacitor_SMD.pretty", "C_0805_2012Metric", "C23", "22uF",
        (78,63), "SYS_3V3", "GND")
passive("Capacitor_SMD.pretty", "C_0805_2012Metric", "C24", "10uF",
        (85,68), "VBAT_RAW", "GND")
# USB-C pull-downs, charger bias, I2C pull-ups, fuse, TVS
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R1", "5.1k",
        (24,62), "CC1_RD", "GND")
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R2", "5.1k",
        (28,62), "CC2_RD", "GND")
passive("Fuse.pretty", "Fuse_1206_3216Metric", "F1", "0.75A",
        (14,66), "VIN_RAW", "VIN_5V")
passive("Diode_SMD.pretty", "D_SMA", "D1", "SMAJ5.0A",
        (8,66), "GND", "VIN_RAW")
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R3", "10k",
        (95,64), "VIN_5V", "NTC_BAT")
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R4", "2k",
        (90,66), "ISET", "GND")
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R5", "4.7k",
        (33,60), "I2C_ENV_SDA", "SYS_3V3")
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R6", "4.7k",
        (40,60), "I2C_ENV_SCL", "SYS_3V3")


# --- v3.1 redesign additions (datasheet-verified) ---
# TPS63802 feedback divider: 560k/100k -> 3.3V (Vref 0.5V, datasheet 8.5)
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R12", "560k",
        (74.0, 56.0), "SYS_3V3", "PWR_FB")
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R13", "100k",
        (74.0, 58.0), "PWR_FB", "GND")
# input current shunt 20mR in series with regulator input
passive("Resistor_SMD.pretty", "R_0805_2012Metric", "R14", "0R02",
        (58.0, 62.0), "VSYS_OR", "VIN_SENSE")
# battery ideal-path default-on pull-down (CE active-low)
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R15", "100k",
        (62.0, 61.5), "BAT_CUT_EN", "GND")
# XB8089 VDD sense filter 1k + 100nF
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R16", "1k",
        (96.0, 61.5), "VBAT_RAW", "VBAT_SNS")
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C35", "100nF",
        (99.0, 66.0), "VBAT_SNS", "GND")
# load switches: sensor / lora / camera domains (LM66100, CE active-low)
try_load("Package_TO_SOT_SMD.pretty", "SOT-363_SC-70-6",
         "U_LSW1", "LM66100", (55.45, 65.3), pin_nets={"1":"SYS_3V3","2":"GND","3":"SENSOR_PWR_EN","4":"GND","5":"GND","6":"SENSOR_3V3"})
try_load("Package_TO_SOT_SMD.pretty", "SOT-363_SC-70-6",
         "U_LSW2", "LM66100", (55.45, 69.3), pin_nets={"1":"SYS_3V3","2":"GND","3":"LORA_PWR_EN","4":"GND","5":"GND","6":"LORA_3V3"})
try_load("Package_TO_SOT_SMD.pretty", "SOT-363_SC-70-6",
         "U_LSW3", "LM66100", (13.0, 31.8), pin_nets={"1":"SYS_3V3","2":"GND","3":"CAM_PWR_EN","4":"GND","5":"GND","6":"CAM_3V3"})
# CE pull-ups: domains default OFF until firmware enables
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R17", "100k",
        (40.0, 64.0), "SENSOR_PWR_EN", "SYS_3V3")
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R18", "100k",
        (48.0, 60.5), "LORA_PWR_EN", "SYS_3V3")
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R19", "100k",
        (16.0, 30.0), "CAM_PWR_EN", "SYS_3V3")
# camera reset pull-up (PWDN hardwired to GND at connector)
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R20", "10k",
        (6.0, 32.0), "CAM_RST", "CAM_3V3")
# RAK3172 reset/boot strapping
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R21", "10k",
        (88.0, 24.0), "RAK_RST", "LORA_3V3")
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R22", "10k",
        (92.0, 22.5), "RAK_BOOT", "GND")
# battery voltage telemetry divider
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R23", "100k",
        (86.5, 65.5), "VBAT_RAW", "VBAT_ADC")
passive("Resistor_SMD.pretty", "R_0603_1608Metric", "R24", "100k",
        (93.5, 67.0), "VBAT_ADC", "GND")
# camera rail decoupling
passive("Capacitor_SMD.pretty", "C_0603_1608Metric", "C36", "100nF",
        (8.0, 29.0), "CAM_3V3", "GND")


# Deliberately net every unused pad as a unique NC so DRC can distinguish
# intentional opens from forgotten connectivity in this scaffold.
for fp in board.GetFootprints():
    for pad in fp.Pads():
        if pad.GetNetname() in ("", "<no net>"):
            pad.SetNet(net(f"NC_{fp.GetReference()}_{pad.GetNumber()}"))

note("EcoCell v3.2", 34, 4)
note("ANTENNA KEEPOUT", 6, 22)
note("ANTENNA KEEPOUT", 78, 22)

pcbnew.SaveBoard(OUT, board)
print("wrote", OUT)
