# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generate the EcoCell v2 bid-platform PCB with pcbnew.

    python3 tools/pcb/gen_v2.py        # system python, pcbnew importable

Outputs hardware/pcb/ecocell-v2.kicad_pcb — 2-layer board, GND zone on
B.Cu. Implements hardware/V2.md + ecocell-v2.kicad_sch:

  LP domain (+3V3, always-on): STM32U535 owns SD/mics/GPS/LoRa/env-I2C/
    PIR/charger-telemetry + the S3 load switch.
  S3 domain (+3V3_S3):         XIAO ESP32-S3 Sense behind TPS27081A.
  Power:  USB-C -> F1/TVS -> BQ24074 (JEITA/TS, power-path) ∥ sled/HARV
    diode-OR -> TPS630252 buck-boost (2.5–12V -> 3V3).

PROVISIONAL MARKS (verify at first-article bring-up):
  - U1 LQFP-64 alternate-function mapping (pad numbers are physical;
    AF table vs DS14204 unverified)
  - RA62 / L76K / ICS-40730 / J_AUX synthesized pad maps
  - J_SD1 CD/WP switch-pad numbering on the Molex socket
  - BQ24074 EP stand-in footprint (VQFN-16-1EP 3x3, RGT EP is 1.6x2.6)
"""

import os
import pcbnew
from pcbnew import VECTOR2I_MM

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "hardware", "pcb", "ecocell-v2.kicad_pcb")
FPLIB = "/usr/share/kicad/footprints"

TRACK = 0.4      # signal
PWR = 0.8        # power
BOARD_W, BOARD_H = 100.0, 100.0

board = pcbnew.NewBoard(os.path.abspath(OUT))
board.GetDesignSettings().m_SolderMaskMinWidth = pcbnew.FromMM(0)
# FreeRouting emits 0.2 mm tracks / ~0.15 mm clearance — legal at
# JLC/Fusion class; design rules must accept them before DSN export.
_ds = board.GetDesignSettings()
try:
    _ds.m_TrackMinWidth = pcbnew.FromMM(0.15)
    _ds.m_MinClearance = pcbnew.FromMM(0.15)
    # MIC1 annular land: copper ring-to-hole is 0.15 mm by design
    # (TDK land pattern); JLC-class NPTH copper keepback is ~0.15 mm.
    _ds.m_HoleClearance = pcbnew.FromMM(0.13)
except Exception:
    pass
del _ds

# ---------------------------------------------------------------- nets
NET_NAMES = [
    "GND", "+3V3", "+3V3_S3", "VIN", "VSYS", "VBAT_RAW", "USB_5V",
    "FUSED_IN", "NTC_BAT", "ISET", "ILIM", "ITERM", "TMR",
    "SW1", "SW2", "+5V_PM", "VBOOST", "FB_NODE", "SW_NODE",
    "NRST", "OSC32_IN", "OSC32_OUT", "VCAP", "GPS_ANT", "U7_FB",
    "S3_R1C1",
    "LP_ADC_MIC1", "LP_ADC_MIC2", "LP_ADC_HYDRO",
    "MIC1_PRE", "MIC2_PRE", "MIC_EN", "AUX_DET", "HYDRO_IN", "HYDRO_PRE",
    "PIR_WAKE", "LP_I2C_SDA", "LP_I2C_SCL",
    "LP_GPS_TXD", "LP_GPS_RXD", "LP_GPS_PPS", "LP_GPS_EN",
    "LP_CHG_STAT", "LP_PG_STAT",
    "SD_SCK", "SD_MOSI", "SD_MISO", "SD_CS", "SD_CD",
    "RA62_SCK", "RA62_MOSI", "RA62_MISO", "RA62_NSS",
    "RA62_BUSY", "RA62_DIO1", "RA62_NRST", "ANT",
    "S3_TX", "S3_RX", "S3_WAKE", "S3_PWR_EN", "S3_DONE",
    "USB_DP", "USB_DM", "EMIT", "EMIT_DRV",
    "I2C_S3_SDA", "I2C_S3_SCL",
    "SWDIO", "SWCLK", "CC1_RD", "CC2_RD", "CTD_S_P", "CTD_S_N",
    # NC pads get unique nets so ERC/DRC sees intentional opens
    "NC5", "NC6", "NC27", "NC45", "NC50", "NC51", "NC52", "NC53",
    "NC54", "NC55", "NC56", "NC57", "NC61", "NC62",
    "NCM5", "NCM7", "NCM8", "NCM11",
    "NCG7", "NCG9", "NCG13", "NCG14", "NCG15", "NCG16", "NCG17",
    "NCG18", "LEDPWR", "HARV_IN",
]
NETS = {}
for i, name in enumerate(NET_NAMES, start=1):
    n = pcbnew.NETINFO_ITEM(board, name)
    n.SetNetCode(i)
    board.Add(n)
    NETS[name] = n


def net(name):
    return NETS[name]


# ---------------------------------------------------------------- edges
def edge(p1, p2):
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(VECTOR2I_MM(*p1))
    s.SetEnd(VECTOR2I_MM(*p2))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(pcbnew.FromMM(0.1))
    board.Add(s)


for a, b in [((0, 0), (BOARD_W, 0)), ((BOARD_W, 0), (BOARD_W, BOARD_H)),
             ((BOARD_W, BOARD_H), (0, BOARD_H)), ((0, BOARD_H), (0, 0))]:
    edge(a, b)

# ---------------------------------------------------------- footprints
FPS = {}


def place(libdir, fpname, ref, value, pos, rot=0.0, pin_nets=None):
    fp = pcbnew.FootprintLoad(os.path.join(FPLIB, libdir), fpname)
    fp.SetReference(ref)
    fp.SetValue(value)
    fp.SetPosition(VECTOR2I_MM(*pos))
    if rot:
        fp.SetOrientationDegrees(rot)
    board.Add(fp)
    for num, n in (pin_nets or {}).items():
        pad = fp.FindPadByNumber(num)
        if pad:
            pad.SetNet(net(n))
    FPS[ref] = fp
    return fp


def pad_xy(ref, num):
    p = FPS[ref].FindPadByNumber(num).GetPosition()
    return (pcbnew.ToMM(p.x), pcbnew.ToMM(p.y))


HDR = "Connector_PinHeader_2.54mm.pretty"


def module_fp(ref, value, pos, pads):
    """Custom SMD-pad module footprint. pads: (num, dx, dy, w, h) rel pos."""
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(ref)
    fp.SetValue(value)
    for num, dx, dy, w, h in pads:
        pad = pcbnew.PAD(fp)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        pad.SetShape(pcbnew.PAD_SHAPE_RECT)
        pad.SetSize(pcbnew.VECTOR2I_MM(w, h))
        pad.SetPosition(pcbnew.VECTOR2I_MM(dx, dy))
        pad.SetLayerSet(pad.SMDMask())
        pad.SetNumber(str(num))
        fp.Add(pad)
    fp.SetPosition(VECTOR2I_MM(*pos))
    board.Add(fp)
    FPS[ref] = fp
    return fp


def module_net(ref, mapping):
    for p in FPS[ref].Pads():
        if p.GetNumber() in mapping:
            p.SetNet(net(mapping[p.GetNumber()]))


# ================================ placement =========================
# U1 STM32U535RET6 LQFP-64 — centre. Pin map VERIFIED against ST
# DS14217 Rev 5 (Table 26, non-SMPS LQFP-64 column).
u1_nets = {
    "1": "+3V3",            # VBAT
    "2": "PIR_WAKE",        # PC13 (RTC_TAMP/WKUP2)
    "3": "OSC32_IN",        # PC14-OSC32_IN
    "4": "OSC32_OUT",       # PC15-OSC32_OUT
    "5": "NC5", "6": "NC6", # PH0-OSC_IN, PH1-OSC_OUT
    "7": "NRST",
    "8": "LP_ADC_MIC1",     # PC0  ADC1_IN1
    "9": "LP_ADC_MIC2",     # PC1  ADC1_IN2
    "10": "LP_ADC_HYDRO",   # PC2  ADC1_IN3
    "11": "AUX_DET",        # PC3  ADC1_IN4
    "12": "GND",            # VSSA
    "13": "+3V3",           # VDDA
    "14": "LP_GPS_PPS",     # PA0
    "15": "SD_CD",          # PA1
    "16": "S3_TX",          # PA2  USART2_TX
    "17": "S3_RX",          # PA3  USART2_RX
    "18": "GND",            # VSS
    "19": "+3V3",           # VDD
    "20": "S3_PWR_EN",      # PA4
    "21": "RA62_SCK",       # PA5  SPI1_SCK
    "22": "RA62_MISO",      # PA6  SPI1_MISO
    "23": "RA62_MOSI",      # PA7  SPI1_MOSI
    "24": "MIC_EN",         # PC4
    "25": "LP_GPS_EN",      # PC5
    "26": "SD_CS",          # PB0
    "27": "NC27",           # PB1 (microSD has no WP pin)
    "28": "GND",            # PB2-BOOT1 tied low
    "29": "LP_GPS_TXD",     # PB10 USART3_TX
    "30": "VCAP",           # VCAP (C_VCAP to GND)
    "31": "GND",            # VSS
    "32": "+3V3",           # VDD
    "33": "LP_GPS_RXD",     # PB12
    "34": "SD_SCK",         # PB13 SPI2_SCK
    "35": "SD_MISO",        # PB14 SPI2_MISO
    "36": "SD_MOSI",        # PB15 SPI2_MOSI
    "37": "RA62_NSS",       # PC6
    "38": "RA62_BUSY",      # PC7
    "39": "RA62_DIO1",      # PC8
    "40": "RA62_NRST",      # PC9
    "41": "S3_DONE",        # PA8
    "42": "S3_WAKE",        # PA9
    "43": "LP_CHG_STAT",    # PA10
    "44": "LP_PG_STAT",     # PA11
    "45": "NC45",           # PA12
    "46": "SWDIO",          # PA13 JTMS/SWDIO
    "47": "GND",            # VSS
    "48": "+3V3",           # VDDUSB
    "49": "SWCLK",          # PA14 JTCK/SWCLK
    "50": "NC50",           # PA15
    "51": "NC51",           # PC10
    "52": "NC52",           # PC11
    "53": "NC53",           # PC12
    "54": "NC54",           # PD2
    "55": "NC55",           # PB3
    "56": "NC56",           # PB4
    "57": "NC57",           # PB5
    "58": "LP_I2C_SCL",     # PB6 I2C1_SCL
    "59": "LP_I2C_SDA",     # PB7 I2C1_SDA
    "60": "GND",            # PH3-BOOT0 tied low -> flash boot
    "61": "NC61",           # PB8
    "62": "NC62",           # PB9
    "63": "GND",            # VSS
    "64": "+3V3"}           # VDD
place("Package_QFP.pretty", "LQFP-64_10x10mm_P0.5mm",
      "U1", "STM32U535RET6", (50, 45), pin_nets=u1_nets)

# X1 RTC crystal + load caps, up against OSC32 pins (left edge, top)
place("Crystal.pretty", "Crystal_SMD_3215-2Pin_3.2x1.5mm",
      "X1", "32.768kHz", (41, 36.5), rot=90,
      pin_nets={"1": "OSC32_IN", "2": "OSC32_OUT"})
place("Capacitor_SMD.pretty", "C_0603_1608Metric", "C1", "12pF",
      (38, 33.5), pin_nets={"1": "OSC32_IN", "2": "GND"})
place("Capacitor_SMD.pretty", "C_0603_1608Metric", "C2", "12pF",
      (38, 39.5), pin_nets={"1": "OSC32_OUT", "2": "GND"})
place("Capacitor_SMD.pretty", "C_0805_2012Metric", "C_VCAP", "4.7uF",
      (43, 54), pin_nets={"1": "VCAP", "2": "GND"})

# U1 decoupling (one per VDD pair)
for ref, pos in [("C3", (43, 37)), ("C4", (57, 37)),
                 ("C5", (57, 52.5)), ("C6", (50, 36.8))]:
    place("Capacitor_SMD.pretty", "C_0805_2012Metric", ref, "100nF",
          pos, pin_nets={"1": "+3V3", "2": "GND"})

# J_SD1 microSD — Molex 104031-0811. Pad map VERIFIED vs official
# KiCad footprint + SD-104031-001 drawing: 1-8 = card contacts
# (SPI mode: 2=CS 3=CMD/MOSI 4=VDD 5=CLK 6=VSS 7=DAT0/MISO),
# pads 9/10 = the two card-detect switch terminals (no WP on microSD).
place("Connector_Card.pretty", "microSD_HC_Molex_104031-0811",
      "J_SD1", "microSD", (28, 70),
      pin_nets={"2": "SD_CS", "3": "SD_MOSI", "4": "+3V3",
                "5": "SD_SCK", "6": "GND", "7": "SD_MISO",
                "9": "SD_CD", "10": "GND", "SH": "GND"})

# MIC1 ICS-40730 — VERIFIED land pattern (TDK DS-000139 r1.1, Fig. 8):
# 4-terminal LGA cavity 4.72x3.76, bottom port. 3x 0.9mm pads at
# 1.2mm pitch, 2.34mm left of the annular GND pad (ring ~2.9/2.0)
# around the 2.0mm acoustic hole. Pin 1=VDD, 2=OUTPUT+, 3=OUTPUT-,
# 4=GND. Single-ended: use pin2, leave pin3 NC (datasheet: do NOT
# ground the unused output).
def mic_fp(ref, value, pos):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(ref)
    fp.SetValue(value)

    def mkpad(num, x, y, w, h, shp, paste=True):
        p = pcbnew.PAD(fp)
        p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        p.SetShape(shp)
        p.SetSize(pcbnew.VECTOR2I_MM(w, h))
        p.SetPosition(pcbnew.VECTOR2I_MM(x, y))
        ls = p.SMDMask()
        if not paste:
            ls.RemoveLayer(pcbnew.F_Paste)
        p.SetLayerSet(ls)
        p.SetNumber(num)
        fp.Add(p)
    mkpad("1", -2.34, -1.2, 0.9, 0.9, pcbnew.PAD_SHAPE_CIRCLE)
    mkpad("2", -2.34, 0.0, 0.9, 0.9, pcbnew.PAD_SHAPE_CIRCLE)
    mkpad("3", -2.34, 1.2, 0.9, 0.9, pcbnew.PAD_SHAPE_CIRCLE)
    # pad 4 annulus: custom pad — copper ring (2.3/2.9mm) + paste ring
    # (2.36/2.84mm) around the 2.0mm acoustic hole, per TDK Fig. 8/9.
    # Anchor sits on the ring at +1.3mm so no pad copper covers the hole.
    import math
    rp = pcbnew.PAD(fp)
    fp.Add(rp)
    rp.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    rp.SetShape(pcbnew.PAD_SHAPE_CUSTOM)
    rp.SetSize(pcbnew.VECTOR2I_MM(0.3, 0.3))
    rp.SetPosition(VECTOR2I_MM(1.35, 0))
    rp.SetLayerSet(rp.SMDMask())
    rp.SetNumber("4")

    def ring_pts(cx, cy, r_out, r_in, n=96):
        pts = [pcbnew.VECTOR2I_MM(cx + r_out * math.cos(2 * math.pi * i / n),
                                  cy + r_out * math.sin(2 * math.pi * i / n))
               for i in range(n + 1)]
        pts += [pcbnew.VECTOR2I_MM(cx + r_in * math.cos(2 * math.pi * i / n),
                                   cy + r_in * math.sin(2 * math.pi * i / n))
                for i in range(n - 1, -2, -1)]
        return pts
    rp.AddPrimitivePoly(pcbnew.F_Cu, ring_pts(-1.35, 0, 1.45, 1.15), 0, True)
    rp.AddPrimitivePoly(pcbnew.F_Paste, ring_pts(-1.35, 0, 1.42, 1.18), 0, True)
    hole = pcbnew.PAD(fp)
    fp.Add(hole)
    hole.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
    hole.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    hole.SetSize(pcbnew.VECTOR2I_MM(2.0, 2.0))
    hole.SetDrillSize(pcbnew.VECTOR2I_MM(2.0, 2.0))
    hole.SetPosition(pcbnew.VECTOR2I_MM(0, 0))
    fp.SetPosition(VECTOR2I_MM(*pos))
    board.Add(fp)
    FPS[ref] = fp
    return fp


mic_fp("MIC1", "ICS-40730", (9, 56))
module_net("MIC1", {"1": "MIC_EN", "2": "MIC1_PRE", "4": "GND"})
# U3 SGM721 dual op-amp (standard SOIC-8: 1=OUTA 2=INA- 3=INA+
# 4=V- 5=INB+ 6=INB- 7=OUTB 8=V+) — unity-gain followers until gain
# network passives are added (first-article note in V2.md).
place("Package_SO.pretty", "SOIC-8_3.9x4.9mm_P1.27mm", "U3", "SGM721",
      (17, 62), pin_nets={"1": "LP_ADC_MIC1", "2": "LP_ADC_MIC1",
                          "3": "MIC1_PRE", "4": "GND", "5": "MIC2_PRE",
                          "6": "LP_ADC_MIC2", "7": "LP_ADC_MIC2",
                          "8": "+3V3"})
# 2.0 mm pitch, 1.4 mm pad height -> 0.6 mm gap (was 2.0 -> touching)
aux_pads = [(1, 0, -2.0, 1.5, 1.4), (2, 0, 0, 1.5, 1.4),
            (3, 0, 2.0, 1.5, 1.4)]
module_fp("J_AUX", "AUX-3.5mm", (8, 68), aux_pads)
module_net("J_AUX", {"1": "MIC2_PRE", "2": "AUX_DET", "3": "GND"})

# hydrophone AFE — OPA2333 dual (SOIC-8; single OPA333 is SOT-23-5).
# Ch A follower for the hydrophone front-end; ch B parked as a
# grounded-input follower on U7_FB (pads 6/7 net-tied).
place("Package_SO.pretty", "SOIC-8_3.9x4.9mm_P1.27mm", "U7", "OPA2333",
      (18, 48), pin_nets={"1": "LP_ADC_HYDRO", "2": "LP_ADC_HYDRO",
                          "3": "HYDRO_PRE", "4": "GND", "5": "GND",
                          "6": "U7_FB", "7": "U7_FB", "8": "+3V3"})
place(HDR, "PinHeader_2x06_P2.54mm_Vertical", "J_HEADS", "HEADS",
      (10, 18), pin_nets={"1": "HYDRO_IN", "2": "CTD_S_P",
                          "3": "CTD_S_N", "4": "EMIT_DRV",
                          "5": "+3V3", "6": "GND", "7": "MIC2_PRE",
                          "8": "AUX_DET", "9": "+5V_PM",
                          "10": "I2C_S3_SDA", "11": "I2C_S3_SCL",
                          "12": "GND"})
place("Capacitor_SMD.pretty", "C_0805_2012Metric", "C_A1", "1uF",
      (12, 42), rot=90, pin_nets={"1": "HYDRO_IN", "2": "HYDRO_PRE"})
place("Resistor_SMD.pretty", "R_0805_2012Metric", "R_B1", "100k",
      (11.5, 44), pin_nets={"1": "+3V3", "2": "HYDRO_PRE"})
place("Resistor_SMD.pretty", "R_0805_2012Metric", "R_B2", "100k",
      (24, 44), pin_nets={"1": "HYDRO_PRE", "2": "GND"})

place(HDR, "PinHeader_1x03_P2.54mm_Vertical", "PIR1", "PIR",
      (10, 36), pin_nets={"1": "PIR_WAKE", "2": "+3V3", "3": "GND"})
place(HDR, "PinHeader_1x05_P2.54mm_Vertical", "J_SWD", "SWD",
      (92, 44), rot=90, pin_nets={"1": "+3V3", "2": "SWDIO",
                                  "3": "GND", "4": "SWCLK",
                                  "5": "NRST"})

# env sensor cluster — I2C on U1 pins 59/60 (top edge) -> upper right
place("Package_LGA.pretty",
      "Bosch_LGA-8_2.5x2.5mm_P0.65mm_ClockwisePinNumbering",
      "MENV1", "BME280", (68, 34),
      pin_nets={"1": "GND", "2": "+3V3", "3": "LP_I2C_SDA",
                "4": "LP_I2C_SCL", "5": "GND", "6": "+3V3",
                "7": "GND", "8": "+3V3"})
bh_pads = ([(i, -0.8, -0.95 + 0.95 * (i - 1), 0.45, 0.55)
            for i in range(1, 4)] +
           [(6, 0.8, -0.95, 0.45, 0.55), (5, 0.8, 0.0, 0.45, 0.55),
            (4, 0.8, 0.95, 0.45, 0.55)])
module_fp("MLUX1", "BH1750", (75, 34), bh_pads)
# BH1750 WSOF6I — VERIFIED: 1=VCC 2=ADDR 3=GND 4=SDA 5=DVI 6=SCL
module_net("MLUX1", {"1": "+3V3", "2": "GND", "3": "GND",
                     "4": "LP_I2C_SDA", "5": "+3V3", "6": "LP_I2C_SCL"})
# AD7746 C4D — VERIFIED vs ADI datasheet: 1=SCL 16=SDA 14=VDD 13=GND.
# C4D electrodes: EXCA(3) drives CTD_S_P, CIN1+(8) senses CTD_S_N;
# CIN1-(7) to GND per datasheet; EXCB/CIN2/VIN/REFIN NC.
place("Package_SO.pretty", "TSSOP-16_4.4x5mm_P0.65mm", "MC4D1",
      "AD7746", (72, 46),
      pin_nets={"1": "LP_I2C_SCL", "3": "CTD_S_P", "7": "GND",
                "8": "CTD_S_N", "13": "GND", "14": "+3V3",
                "16": "LP_I2C_SDA"})
place("Resistor_SMD.pretty", "R_0805_2012Metric", "R6", "4.7k",
      (80, 40), pin_nets={"1": "+3V3", "2": "LP_I2C_SCL"})
place("Resistor_SMD.pretty", "R_0805_2012Metric", "R7", "4.7k",
      (80, 43), pin_nets={"1": "+3V3", "2": "LP_I2C_SDA"})

# LoRa module (HT-RA62) — VERIFIED vs Heltec HT-RA62(Rev1.1) pin map +
# reference design. 16x17mm, 8 stamp pads/edge, left col 1-8
# (top->bottom: ANT,GND,3V3,RST,TXEN,DIO1,DIO2,DIO3), right col 16-9
# (top->bottom: GND,NSS,MOSI,MISO,SCK,RXEN,BUSY,GND). TXEN/RXEN are
# NC on the host — the module's own 0R jumpers handle the RF switch
# (Heltec reference design leaves them unconnected).
ra62_pads = ([(i, -8.5, -7.0 + 2.0 * (i - 1), 1.2, 1.6)
              for i in range(1, 9)] +
             [(i, 8.5, 7.0 - 2.0 * (i - 9), 1.2, 1.6)
              for i in range(9, 17)])
module_fp("MLOR1", "HT-RA62", (80, 14), ra62_pads)
module_net("MLOR1", {"1": "ANT", "2": "GND", "3": "+3V3",
                     "4": "RA62_NRST", "5": "NCM5", "6": "RA62_DIO1",
                     "7": "NCM7", "8": "NCM8", "9": "GND",
                     "10": "RA62_BUSY", "11": "NCM11", "12": "RA62_SCK",
                     "13": "RA62_MISO", "14": "RA62_MOSI",
                     "15": "RA62_NSS", "16": "GND"})
j_ant_pads = [(1, 0, 0, 2.0, 1.6), (2, 0, -4.25, 2.0, 1.6),
              (2, 0, 4.25, 2.0, 1.6)]
module_fp("J_ANT", "SMA-EDGE", (97.5, 14), j_ant_pads)
module_net("J_ANT", {"1": "ANT", "2": "GND"})

# GNSS module (L76K LCC-18) — VERIFIED vs Quectel L76K Hardware
# Design V1.x pin assignment: left col 1-9 top->bottom
# (GND,TXD,RXD,1PPS,WAKE_UP,V_BCKP,RESV,VCC,RESET_N), right col
# 10-18 bottom->top (GND,RF_IN,GND,ANTON,VDD_RF,RESV,RESV,RESV,SET).
# V_BCKP tied to VCC (no backup battery). RESERVED pads left NC.
l76k_pads = ([(i, -4.55, -4.4 + 1.1 * (i - 1), 0.8, 0.7)
              for i in range(1, 10)] +
             [(i, 4.55, 4.4 - 1.1 * (i - 10), 0.8, 0.7)
              for i in range(10, 19)])
module_fp("MGPS1", "L76K", (82, 27), l76k_pads)
module_net("MGPS1", {"1": "GND", "2": "LP_GPS_RXD", "3": "LP_GPS_TXD",
                     "4": "LP_GPS_PPS", "5": "LP_GPS_EN", "6": "+3V3",
                     "7": "NCG7", "8": "+3V3", "9": "NCG9", "10": "GND",
                     "11": "GPS_ANT", "12": "GND", "13": "NCG13",
                     "14": "NCG14", "15": "NCG15", "16": "NCG16",
                     "17": "NCG17", "18": "NCG18"})
# GPS antenna feed pad (passive antenna / coax pigtail)
gant_pads = [(1, 0, 0, 1.6, 2.0), (2, 0, -3.0, 1.6, 2.0)]
module_fp("J_GANT", "GPS-ANT-PAD", (51, 80), gant_pads)
module_net("J_GANT", {"1": "GPS_ANT", "2": "GND"})

# S3 domain: load switch then XIAO Sense (same castellated pattern as v1)
# TPS27081A load switch — VERIFIED vs TI SLVSBE9E: 1=R2(GND) 2,3=VOUT
# 4=VIN 5=ON/OFF 6=R1/C1 (required pull-up to VIN via R_LS).
place("Package_TO_SOT_SMD.pretty", "SOT-23-6", "U4", "TPS27081A",
      (70, 58), pin_nets={"1": "GND", "2": "+3V3_S3", "3": "+3V3_S3",
                          "4": "+3V3", "5": "S3_PWR_EN", "6": "S3_R1C1"})
place("Resistor_SMD.pretty", "R_0805_2012Metric", "R_LS", "100k",
      (66, 52), pin_nets={"1": "+3V3", "2": "S3_R1C1"})
xiao_pads = [(i, -8.89, -7.62 + 2.54 * (i - 1), 1.4, 2.2)
             for i in range(1, 8)]
xiao_pads += [(i, 8.89, -7.62 + 2.54 * (i - 8), 1.4, 2.2)
              for i in range(8, 15)]
module_fp("MS31", "XIAO-ESP32S3-SENSE", (85, 55), xiao_pads)
# pins: 1=S3_RX 2=S3_TX 3=S3_DONE 4=S3_WAKE 5=I2C_S3_SDA 6=I2C_S3_SCL
#       7=EMIT | 8=+5V_PM 9=GND 10=+3V3_S3 11..13 NC 14=NC
module_net("MS31", {"1": "S3_RX", "2": "S3_TX", "3": "S3_DONE",
                    "4": "S3_WAKE", "5": "I2C_S3_SDA", "6": "I2C_S3_SCL",
                    "7": "EMIT", "8": "+5V_PM", "9": "GND",
                    "10": "+3V3_S3"})
place("Package_TO_SOT_SMD.pretty", "SOT-23", "Q1", "2N7002",
      (74, 64), pin_nets={"1": "GND", "2": "EMIT", "3": "EMIT_DRV"})
place(HDR, "PinHeader_1x02_P2.54mm_Vertical", "J_EMIT", "EMIT-40k",
      (74, 70), pin_nets={"1": "EMIT_DRV", "2": "+3V3"})
place(HDR, "PinHeader_1x05_P2.54mm_Vertical", "MPM1", "SPS30-HDR",
      (95, 60), pin_nets={"1": "+5V_PM", "2": "GND",
                          "3": "I2C_S3_SDA", "4": "I2C_S3_SCL",
                          "5": "GND"})

# ============================== power section =======================
# USB-C -> polyfuse+TVS -> BQ24074 IN; OUT=VSYS, BAT=sled; diode-OR
# (VSYS, VBAT_RAW, HARV) -> VIN -> TPS630252 -> +3V3.
# HRO 16-pin mid-mount: SMD signal pads (no PTH B-row to collide),
# JLC-stock class. Same A/B pad naming as the Amphenol part.
place("Connector_USB.pretty", "USB_C_Receptacle_HRO_TYPE-C-31-M-12",
      "J_USB", "USB-C", (50, 92),
      pin_nets={"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND",
                "A4": "USB_5V", "B4": "USB_5V", "A9": "USB_5V",
                "B9": "USB_5V", "A5": "CC1_RD", "B5": "CC2_RD",
                "A6": "USB_DP", "A7": "USB_DM", "SH": "GND"})
# each CC line needs its own 5.1k Rd — a shared pull-down misdetects VCONN
place("Resistor_SMD.pretty", "R_0603_1608Metric", "R_CC1", "5.1k",
      (44, 85), pin_nets={"1": "CC1_RD", "2": "GND"})
place("Resistor_SMD.pretty", "R_0603_1608Metric", "R_CC2", "5.1k",
      (46, 85), pin_nets={"1": "CC2_RD", "2": "GND"})
place("Fuse.pretty", "Fuse_1206_3216Metric", "F1", "0.75A",
      (40, 90), pin_nets={"1": "USB_5V", "2": "FUSED_IN"})
place("Diode_SMD.pretty", "D_SMA", "D3", "SMAJ5.0A", (37, 92), rot=180,
      pin_nets={"1": "FUSED_IN", "2": "GND"})

place("Package_DFN_QFN.pretty",
      "QFN-16-1EP_3x3mm_P0.5mm_EP1.75x1.75mm", "U5", "BQ24074",
      (58, 85),
      pin_nets={"1": "NTC_BAT", "2": "VBAT_RAW", "3": "VBAT_RAW",
                "4": "GND", "5": "GND", "6": "FUSED_IN",
                "7": "LP_PG_STAT", "8": "GND", "9": "LP_CHG_STAT",
                "10": "VSYS", "11": "VSYS", "12": "ILIM",
                "13": "FUSED_IN", "14": "TMR", "15": "ITERM",
                "16": "ISET", "17": "GND"})
place("Resistor_SMD.pretty", "R_0603_1608Metric", "R_ISET", "2.2k",
      (53, 83), pin_nets={"1": "ISET", "2": "GND"})
place("Resistor_SMD.pretty", "R_0603_1608Metric", "R_ILIM", "1.1k",
      (53, 86), pin_nets={"1": "ILIM", "2": "GND"})
place("Resistor_SMD.pretty", "R_0603_1608Metric", "R_ITERM", "10k",
      (63, 83), pin_nets={"1": "ITERM", "2": "GND"})
place("Capacitor_SMD.pretty", "C_0603_1608Metric", "C_TMR", "100nF",
      (63, 87), pin_nets={"1": "TMR", "2": "GND"})
place("Capacitor_SMD.pretty", "C_0805_2012Metric", "C_VSYS", "10uF",
      (60, 92), pin_nets={"1": "VSYS", "2": "GND"})
place("Capacitor_SMD.pretty", "C_0805_2012Metric", "C_BAT", "10uF",
      (48, 84), pin_nets={"1": "VBAT_RAW", "2": "GND"})

place(HDR, "PinHeader_1x03_P2.54mm_Vertical", "J_BAT1", "SLED",
      (14, 88), pin_nets={"1": "VBAT_RAW", "2": "GND", "3": "NTC_BAT"})
place("Resistor_SMD.pretty", "R_0603_1608Metric", "R_NTC", "10k",
      (20, 82), pin_nets={"1": "NTC_BAT", "2": "GND"})
place(HDR, "PinHeader_1x02_P2.54mm_Vertical", "J_HARV", "HARV",
      (36, 78), pin_nets={"1": "HARV_IN", "2": "GND"})
place("Diode_SMD.pretty", "D_SMA", "D_HARV", "SS34", (36, 83),
      pin_nets={"1": "HARV_IN", "2": "VBAT_RAW"})
place("Diode_SMD.pretty", "D_SMA", "D_OR", "SS14", (68, 85),
      pin_nets={"1": "VBAT_RAW", "2": "VIN"})
place("Diode_SMD.pretty", "D_SMA", "D_OR2", "SS14", (68, 90),
      pin_nets={"1": "VSYS", "2": "VIN"})

# TPS630252 fixed-3V3 buck-boost (RNC-14: 1=L2 2=PGND 3=L1 4-6=VIN
# 7=VINA 8=EN 9=GND 10=PFM 11=FB 12-14=VOUT; EP=PGND -> pad 15)
place("Package_DFN_QFN.pretty",
      "DHVQFN-14-1EP_2.5x3mm_P0.5mm_EP1x1.5mm", "U6", "TPS630252",
      (78, 84),
      pin_nets={"1": "SW2", "2": "GND", "3": "SW1", "4": "VIN",
                "5": "VIN", "6": "VIN", "7": "VIN", "8": "VIN",
                "9": "GND", "10": "GND", "11": "+3V3", "12": "+3V3",
                "13": "+3V3", "14": "+3V3", "15": "GND"})
place("Inductor_SMD.pretty", "L_1008_2520Metric", "L1", "2.2uH",
      (73, 80), pin_nets={"1": "SW1", "2": "SW2"})
place("Capacitor_SMD.pretty", "C_0805_2012Metric", "C_IN", "10uF",
      (84, 80), pin_nets={"1": "VIN", "2": "GND"})
place("Capacitor_SMD.pretty", "C_0805_2012Metric", "C_OUT", "22uF",
      (84, 88), pin_nets={"1": "+3V3", "2": "GND"})

# +5V_PM boost (SPS30/head rail) — MT3608 block, v1-proven geometry
place("Package_TO_SOT_SMD.pretty", "SOT-23-6", "U8", "MT3608",
      (90, 86), pin_nets={"1": "SW_NODE", "2": "GND", "3": "FB_NODE",
                          "4": "VBAT_RAW", "5": "VBAT_RAW"})
place("Inductor_SMD.pretty", "L_1008_2520Metric", "L2", "22uH",
      (88, 80), pin_nets={"1": "VBAT_RAW", "2": "SW_NODE"})
place("Diode_SMD.pretty", "D_SMA", "D_BST", "SS14", (91, 79), rot=0,
      pin_nets={"1": "VBOOST", "2": "SW_NODE"})
place("Resistor_SMD.pretty", "R_0805_2012Metric", "R_FB1", "75k",
      (95, 86), pin_nets={"1": "VBOOST", "2": "FB_NODE"})
place("Resistor_SMD.pretty", "R_0805_2012Metric", "R_FB2", "10k",
      (92, 93), pin_nets={"1": "FB_NODE", "2": "GND"})
place("Capacitor_SMD.pretty", "C_0805_2012Metric", "C_BST", "22uF",
      (90, 91), pin_nets={"1": "VBOOST", "2": "GND"})
place(HDR, "PinHeader_1x02_P2.54mm_Vertical", "J_5V", "5V-JOIN",
      (97, 73), pin_nets={"1": "VBOOST", "2": "+5V_PM"})

# status LED + fiducials + mounting holes (v1 conventions)
place("Resistor_SMD.pretty", "R_0805_2012Metric", "R2", "1k",
      (62, 20), pin_nets={"1": "+3V3", "2": "LEDPWR"})
place("LED_SMD.pretty", "LED_0805_2012Metric", "LED1", "PWR-GRN",
      (66, 20), rot=180, pin_nets={"1": "GND", "2": "LEDPWR"})
for i, pos in enumerate([(10, 10), (90, 8), (10, 76)], start=1):
    place("Fiducial.pretty", "Fiducial_1mm_Mask3mm",
          "FID%d" % i, "FID", pos)
for i, pos in enumerate([(5, 5), (95, 5), (5, 95), (95, 95)], start=1):
    place("MountingHole.pretty", "MountingHole_3.2mm_M3",
          "H%d" % i, "M3", pos)
    # tie the mounting annulus to GND (chassis ground = board ground);
    # <no net> annulus touching the pours is a real short otherwise
    for _p in FPS["H%d" % i].Pads():
        _p.SetNet(net("GND"))




# ---- respin: pin-side-aware placement (routes fan out, not across) --
NEWPOS = {
    "U1": (50, 48),
    "X1": (40, 41), "C1": (37, 42), "C2": (37, 45), "C_VCAP": (58, 57),
    "C3": (41, 43), "C4": (59, 43), "C5": (59, 53), "C6": (41, 53),
    "J_SD1": (64, 80),
    "MIC1": (7, 32), "U3": (13, 36), "J_AUX": (8, 42),
    # hydro AFE row: C_A1/R_B1 clear U7's courtyard (was colliding)
    "U7": (15, 50), "C_A1": (11, 42.5), "R_B1": (9, 48), "R_B2": (22, 50),
    # PIR1 clears MIC1; FID3 clears J_HEADS
    "J_HEADS": (8, 64), "PIR1": (8, 19), "J_SWD": (60, 28),
    "MENV1": (70, 38), "MLUX1": (78, 38), "MC4D1": (74, 50),
    "R6": (82, 46), "R7": (82, 49),
    "MLOR1": (84, 14), "J_ANT": (97.5, 14), "MGPS1": (48, 74),
    # Q1/J_EMIT pulled west of the SD socket + XIAO courtyard
    "U4": (66, 64), "MS31": (82, 72), "Q1": (60, 68),
    "J_EMIT": (40, 72), "MPM1": (94, 70),
    "J_USB": (16, 92), "R_CC1": (26, 89), "R_CC2": (26, 85),
    "F1": (26, 93), "D3": (30, 96),
    "U5": (38, 88), "R_ISET": (34, 84), "R_ILIM": (34, 91),
    "R_ITERM": (43, 84), "C_TMR": (43, 91), "C_VSYS": (44, 94),
    "C_BAT": (30, 84), "J_BAT1": (8, 84), "R_NTC": (14, 82),
    # D_HARV drops below J_HARV's courtyard
    "J_HARV": (20, 76), "D_HARV": (20, 84),
    "D_OR": (52, 84), "D_OR2": (52, 90),
    # U6/L1 drop below J_SD1's courtyard; C_IN east of it
    "U6": (62, 91), "L1": (56, 94), "C_IN": (73, 88), "C_OUT": (68, 93),
    "U8": (78, 86), "L2": (76, 92), "D_BST": (84, 79),
    "R_FB1": (86, 90), "R_FB2": (86, 95), "C_BST": (82, 92),
    # J_5V clears H4 + MPM1
    "J_5V": (90, 87), "R2": (52, 30), "LED1": (56, 30),
    "C2": (36, 46), "C3": (40.5, 46.5), "FID2": (86, 8), "FID3": (16, 78),
}
for _ref, _pos in NEWPOS.items():
    FPS[_ref].SetPosition(VECTOR2I_MM(*_pos))

def seg(pts, layer, width, netname):
    t = pcbnew.PCB_TRACK(board)
    t.SetLayer(layer)
    t.SetWidth(pcbnew.FromMM(width))
    t.SetNet(net(netname))
    t.SetStart(VECTOR2I_MM(*pts[0]))
    t.SetEnd(VECTOR2I_MM(*pts[-1]))
    board.Add(t)


def via(pos, netname, w=0.8, drill=0.4):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(VECTOR2I_MM(*pos))
    v.SetWidth(pcbnew.FromMM(w))
    v.SetDrill(pcbnew.FromMM(drill))
    v.SetNet(net(netname))
    board.Add(v)


# pad-xy -> owning-footprint centre, so stubs leave along the pad's
# outward axis instead of clipping fine-pitch neighbours
PAD_CENTER = {}


def rec_center(ref):
    c = FPS[ref].GetPosition()
    for p in FPS[ref].Pads():
        pos = p.GetPosition()
        PAD_CENTER[(round(pcbnew.ToMM(pos.x), 2),
                    round(pcbnew.ToMM(pos.y), 2))] = \
            (pcbnew.ToMM(c.x), pcbnew.ToMM(c.y))


def stub_out(pt, dist=3.0):
    """Via position `dist` mm from pad along its outward axis."""
    cx, cy = PAD_CENTER.get((round(pt[0], 2), round(pt[1], 2)),
                            (50, 50))
    dx, dy = pt[0] - cx, pt[1] - cy
    if abs(dx) >= abs(dy):
        return (pt[0] + (dist if dx >= 0 else -dist), pt[1])
    return (pt[0], pt[1] + (dist if dy >= 0 else -dist))


def lroute(a, b, netname, width=TRACK):
    """Route pad-xy a -> pad-xy b. Short hops: F.Cu Manhattan L.
    Long hops: via-hop — F.Cu stubs, L-route between vias on B.Cu."""
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    if dx < 0.01 or dy < 0.01:
        seg([a, b], pcbnew.F_Cu, width, netname)
        return
    seg([a, (b[0], a[1])], pcbnew.F_Cu, width, netname)
    seg([(b[0], a[1]), b], pcbnew.F_Cu, width, netname)


def chain(pads, netname, width=TRACK):
    """L-route pads in sequence: [(ref, padnum), ...]"""
    for i in range(len(pads) - 1):
        lroute(pad_xy(*pads[i]), pad_xy(*pads[i + 1]), netname, width)



for _ref in FPS:
    rec_center(_ref)

# -- pours: GND on both layers; +3V3 second pour on B.Cu at lower
# priority so PTH/SMD +3V3 pads attach through the plane, not stubs.
# GND must out-prioritize +3V3 on B.Cu — it's the stitch plane
for layer, netname, prio in ((pcbnew.F_Cu, "GND", 0),
                             (pcbnew.B_Cu, "+3V3", 1),
                             (pcbnew.B_Cu, "GND", 2)):
    zone = pcbnew.ZONE(board)
    zone.SetLayer(layer)
    zone.SetNet(net(netname))
    try:
        zone.SetAssignedPriority(prio)
    except AttributeError:
        pass
    zone.SetMinThickness(pcbnew.FromMM(0.15))
    try:
        zone.SetLocalClearance(pcbnew.FromMM(0.25))
        zone.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    except AttributeError:
        pass
    zone.SetFillMode(pcbnew.ZONE_FILL_MODE_POLYGONS)
    zone.Outline().NewOutline()
    for px, py in [(0.5, 0.5), (BOARD_W - 0.5, 0.5),
                   (BOARD_W - 0.5, BOARD_H - 0.5), (0.5, BOARD_H - 0.5)]:
        zone.Outline().Append(VECTOR2I_MM(px, py))
    board.Add(zone)


# keep pours back from open NPTHs: MIC1's acoustic port must stay
# copper-free across the sound path; J_USB shell holes need drill margin.
# pour-only keepouts — tracks/vias may still enter to reach pads.
def _pour_keepout(cx, cy, r):
    import math
    ka = pcbnew.ZONE(board)
    ka.SetIsRuleArea(True)
    ka.SetDoNotAllowZoneFills(True)
    ka.SetDoNotAllowPads(False)
    ka.SetDoNotAllowTracks(False)
    ka.SetDoNotAllowVias(False)
    ka.SetDoNotAllowFootprints(False)
    ka.SetLayerSet(pcbnew.LSET.ExternalCuMask())
    ka.Outline().NewOutline()
    for i in range(33):
        a = 2 * math.pi * i / 32
        ka.Outline().Append(VECTOR2I_MM(cx + r * math.cos(a),
                                        cy + r * math.sin(a)))
    board.Add(ka)


for _pp in FPS["MIC1"].Pads():
    if _pp.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
        _pos = _pp.GetPosition()
        _pour_keepout(pcbnew.ToMM(_pos.x), pcbnew.ToMM(_pos.y), 1.5)
for _pp in FPS["J_USB"].Pads():
    if _pp.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
        _pos = _pp.GetPosition()
        _pour_keepout(pcbnew.ToMM(_pos.x), pcbnew.ToMM(_pos.y),
                      pcbnew.ToMM(_pp.GetDrillSize().x) / 2 + 0.4)

# board-edge GND pads on the power bricks sit in a pour channel too
# narrow for 2 thermal spokes — connect them solid instead
for _ref, _pins in (("U5", ("4", "5")), ("U6", ("2",))):
    for _pp in FPS[_ref].Pads():
        if _pp.GetNumber() in _pins:
            _pp.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

# plane stubs for pads the zones can't reach (bottom-pad SMD,
# castellated module edges): outward-axis stub -> via into B.Cu pour.
# GND and +3V3 only — signal stubs belong to the router. Skip a stub
# when its via would land on a foreign pad or crowd another stub via.
import math as _m
_PADS = []
for _ref in FPS:
    for _p in FPS[_ref].Pads():
        _pos = _p.GetPosition()
        _nm = _p.GetNet().GetNetname() if _p.GetNet() else ""
        _PADS.append((pcbnew.ToMM(_pos.x), pcbnew.ToMM(_pos.y), _nm))
_VIAS = []


def _stub_ok(vp, nm, gp=None):
    for px, py, pnm in _PADS:
        if pnm != nm:
            if _m.hypot(vp[0] - px, vp[1] - py) < 1.0:
                return False
            if gp is not None:
                # sample the stub corridor for foreign pads it clips
                for t in (0.35, 0.65):
                    mx = gp[0] + (vp[0] - gp[0]) * t
                    my = gp[1] + (vp[1] - gp[1]) * t
                    if _m.hypot(mx - px, my - py) < 0.75:
                        return False
    for vx, vy, vnm in _VIAS:
        if _m.hypot(vp[0] - vx, vp[1] - vy) < (0.8 if vnm == nm else 1.1):
            return False
    return True


for ref in FPS:
    for p in FPS[ref].Pads():
        if p.GetNet() and p.GetNet().GetNetname() in ("GND", "+3V3") \
                and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD:
            pos = p.GetPosition()
            gp = (pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y))
            nm = p.GetNet().GetNetname()
            vp = stub_out(gp, 1.4)
            if not (2 < vp[0] < 98 and 2 < vp[1] < 98) \
                    or not _stub_ok(vp, nm, gp):
                continue
            seg([gp, vp], pcbnew.F_Cu, 0.25, nm)
            via(vp, nm, w=0.6, drill=0.3)
            _VIAS.append((vp[0], vp[1], nm))

# plane stitching vias — same foreign-pad/co-located guard as stubs
for pos in [(25, 25), (60, 62), (35, 60), (70, 75), (88, 34), (20, 80),
            (50, 75), (90, 50), (57, 57), (45, 50), (55, 55), (30, 55),
            (65, 48), (50, 60), (40, 46), (65, 68), (25, 62), (72, 42),
            (42, 60), (58, 46), (35, 50), (48, 68)]:
    if _stub_ok(pos, "GND"):
        via(pos, "GND")
        _VIAS.append((pos[0], pos[1], "GND"))

# fill zones so DRC sees GND connectivity
pcbnew.ZONE_FILLER(board).Fill(board.Zones())

pcbnew.SaveBoard(os.path.abspath(OUT), board)
print("wrote", OUT)
