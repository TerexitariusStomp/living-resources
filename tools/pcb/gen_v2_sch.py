# SPDX-License-Identifier: AGPL-3.0-or-later
"""gen_v2_sch.py — emit the v2 bid-platform schematic as .kicad_sch.

Same convention as net2sch.py: box symbols whose pins carry net labels —
connectivity-exact, ERC-checkable, reviewable. This file IS the v2
design source: every locked decision from hardware/V2.md lands here.

  LP domain (always-on +3V3):  STM32U5 recorder owns mic/SD/RTC/GPS/
                               LoRa/env-I2C/PIR + the S3 load switch.
  S3 domain (+3V3_S3):         XIAO ESP32-S3 Sense — camera/ML/uplink/
                               BLE-config bursts, then rail cut.
  Power:  USB→BQ24074(TS/JEITA power-path) ∥ sled/HARV diode-OR →
          TPS630250 buck-boost (2.5–12V in: AA/NiMH/18650/Li-SOCl2).

Run: python3 tools/pcb/gen_v2_sch.py
"""
import os
import re
import uuid as U

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "hardware", "pcb",
                                    "ecocell-v2.kicad_sch"))
SHEET_UUID = str(U.uuid4())

# (ref, value, footprint, [(pin_num, net), ...])
COMPS = [
    # ── LP domain ────────────────────────────────────────────────────
    # LQFP-64 pad numbers follow the L4/U5-RET6 pinout pattern.
    # AF mapping provisional — verify vs DS14204 at first article.
    ("U1", "STM32U535RET6", "Package_QFP:LQFP-64_10x10mm_P0.5mm", [
        ("1", "+3V3"), ("2", "PIR_WAKE"), ("3", "OSC32_IN"),
        ("4", "OSC32_OUT"), ("5", "NC5"), ("6", "NC6"), ("7", "LP_NRST"),
        ("8", "LP_ADC_MIC1"), ("9", "LP_ADC_MIC2"), ("10", "LP_ADC_HYDRO"),
        ("11", "AUX_DET"), ("12", "GND"), ("13", "+3V3"),
        ("14", "LP_GPS_PPS"), ("15", "SD_CD"), ("16", "S3_TX"),
        ("17", "S3_RX"), ("18", "GND"), ("19", "+3V3"),
        ("20", "S3_PWR_EN"), ("21", "RA62_SCK"), ("22", "RA62_MISO"),
        ("23", "RA62_MOSI"), ("24", "MIC_EN"), ("25", "LP_GPS_EN"),
        ("26", "SD_CS"), ("27", "SD_WP"), ("28", "GND"),
        ("29", "LP_GPS_TXD"), ("30", "LP_GPS_RXD"), ("31", "VCAP"),
        ("32", "GND"), ("33", "+3V3"), ("34", "SD_SCK"),
        ("35", "SD_MISO"), ("36", "SD_MOSI"), ("37", "RA62_NSS"),
        ("38", "RA62_BUSY"), ("39", "RA62_DIO1"), ("40", "RA62_NRST"),
        ("41", "S3_DONE"), ("42", "S3_WAKE"), ("43", "LP_CHG_STAT"),
        ("44", "LP_PG_STAT"), ("45", "NC45"), ("46", "NC46"),
        ("47", "SWDIO"), ("48", "+3V3"), ("49", "GND"), ("50", "SWCLK"),
        ("51", "NC51"), ("52", "NC52"), ("53", "NC53"), ("54", "NC54"),
        ("55", "NC55"), ("56", "NC56"), ("57", "NC57"), ("58", "NC58"),
        ("59", "LP_I2C_SCL"), ("60", "LP_I2C_SDA"), ("61", "GND"),
        ("62", "NC62"), ("63", "NC63"), ("64", "+3V3"),
    ]),
    ("J_SD1", "microSD — LP domain socket", "Connector_Card:microSD", [
        ("1", "SD_MISO"), ("2", "SD_CS"), ("3", "SD_SCK"),
        ("4", "+3V3"), ("5", "GND"), ("6", "GND"),
        ("7", "SD_MOSI"), ("8", "SD_CD"), ("9", "SD_WP"),
    ]),
    ("MIC1", "ICS-40730 analog MEMS", "Sensor_Audio:ICS-40730", [
        ("1", "+3V3"), ("2", "GND"), ("3", "MIC_EN"), ("4", "MIC1_PRE"),
    ]),
    ("U3", "SGM721 dual mic preamp", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", [
        ("1", "MIC1_PRE"), ("2", "LP_ADC_MIC1"),
        ("3", "MIC2_PRE"), ("4", "LP_ADC_MIC2"),
        ("8", "+3V3"), ("9", "GND"),
    ]),
    ("J_AUX", "aux mic jack 3.5mm", "Connector_Audio:Jack_3.5mm", [
        ("1", "MIC2_PRE"), ("2", "AUX_DET"), ("3", "GND"),
    ]),
    ("MGPS1", "Heltec L76K GNSS", "Module:Heltec_L76K", [
        ("1", "+3V3"), ("2", "GND"), ("3", "LP_GPS_TXD"),
        ("4", "LP_GPS_RXD"), ("5", "LP_GPS_PPS"), ("6", "LP_GPS_EN"),
    ]),
    ("MLOR1", "Heltec HT-RA62 LoRa", "Module:Heltec_HT-RA62", [
        ("1", "+3V3"), ("2", "GND"), ("3", "RA62_SCK"),
        ("4", "RA62_MOSI"), ("5", "RA62_MISO"), ("6", "RA62_NSS"),
        ("7", "RA62_BUSY"), ("8", "RA62_DIO1"), ("9", "RA62_NRST"),
        ("10", "ANT"),
    ]),
    ("X1", "32.768kHz RTC crystal", "Crystal:SMD-3225_2Pin", [
        ("1", "OSC32_IN"), ("2", "OSC32_OUT"),
    ]),
    ("C1", "12pF", "Capacitor_SMD:C_0603", [("1", "OSC32_IN"), ("2", "GND")]),
    ("C2", "12pF", "Capacitor_SMD:C_0603", [("1", "OSC32_OUT"), ("2", "GND")]),
    ("J_SWD", "SWD header 1x05", "Connector_PinHeader_2.54mm:1x05", [
        ("1", "+3V3"), ("2", "SWDIO"), ("3", "GND"),
        ("4", "SWCLK"), ("5", "LP_NRST"),
    ]),

    # ── LP env heads ─────────────────────────────────────────────────
    ("MENV1", "BME280 module", "Module:Grove_BME280", [
        ("1", "+3V3"), ("2", "GND"), ("3", "LP_I2C_SDA"), ("4", "LP_I2C_SCL"),
    ]),
    ("MLUX1", "BH1750 module", "Module:Grove_BH1750", [
        ("1", "+3V3"), ("2", "GND"), ("3", "LP_I2C_SDA"), ("4", "LP_I2C_SCL"),
    ]),
    ("MC4D1", "AD7746 C4D module", "Module:AD7746_eval", [
        ("1", "+3V3"), ("2", "GND"), ("3", "LP_I2C_SDA"), ("4", "LP_I2C_SCL"),
        ("5", "CTD_S_P"), ("6", "CTD_S_N"),
    ]),
    ("U7", "MAX9814 hydrophone preamp", "Package_SO:SOIC-14", [
        ("1", "HYDRO_IN"), ("2", "LP_ADC_HYDRO"),
        ("3", "MIC_EN"), ("14", "+3V3"), ("7", "GND"),
    ]),
    ("PIR1", "AM312 PIR", "Sensor_Motion:AM312", [
        ("1", "+3V3"), ("2", "GND"), ("3", "PIR_WAKE"),
    ]),

    # ── S3 domain ────────────────────────────────────────────────────
    ("U4", "TPS27081A load switch — S3 rail", "Package_TO_SOT_SMD:SOT-23-6", [
        ("1", "+3V3"), ("2", "GND"), ("3", "S3_PWR_EN"),
        ("4", "GND"), ("5", "GND"), ("6", "+3V3_S3"),
    ]),
    ("MS31", "XIAO ESP32-S3 Sense", "Module:Seeed_XIAO_ESP32S3_Sense", [
        ("1", "+3V3_S3"), ("2", "GND"),
        ("3", "S3_RX"), ("4", "S3_TX"), ("5", "S3_DONE"), ("6", "S3_WAKE"),
        ("7", "EMIT"), ("8", "I2C_S3_SDA"), ("9", "I2C_S3_SCL"),
        ("10", "+5V_PM"), ("11", "USB_DP"), ("12", "USB_DM"),
    ]),
    ("Q1", "2N7000 emit gate", "Package_TO_SOT_SMD:SOT-23", [
        ("1", "GND"), ("2", "EMIT"), ("3", "EMIT_DRV"),
    ]),
    ("MPM1", "Sensirion SPS30 — AQ bids only", "Module:Sensirion_SPS30", [
        ("1", "+5V_PM"), ("2", "GND"), ("3", "I2C_S3_SDA"), ("4", "I2C_S3_SCL"),
    ]),

    # ── power ────────────────────────────────────────────────────────
    ("J_USB", "USB-C", "Connector_USB:USB-C_Receptacle", [
        ("1", "USB_5V"), ("2", "USB_DP"), ("3", "USB_DM"),
        ("4", "CC_RD"), ("5", "GND"), ("6", "GND"),
    ]),
    ("R_CC", "5.1k", "Resistor_SMD:R_0603", [("1", "CC_RD"), ("2", "GND")]),
    # BQ24074 RGT-16 pinout per TI datasheet §7 (verified, not provisional)
    ("U5", "BQ24074 JEITA charger", "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm", [
        ("1", "NTC_BAT"), ("2", "VBAT_RAW"), ("3", "VBAT_RAW"),
        ("4", "GND"), ("5", "GND"), ("6", "FUSED_IN"),
        ("7", "LP_PG_STAT"), ("8", "GND"), ("9", "LP_CHG_STAT"),
        ("10", "VSYS"), ("11", "VSYS"), ("12", "ILIM"),
        ("13", "FUSED_IN"), ("14", "TMR"), ("15", "ITERM"),
        ("16", "ISET"), ("17", "GND"),
    ]),
    ("R_ILIM", "1.1k input-limit set", "Resistor_SMD:R_0603", [
        ("1", "ILIM"), ("2", "GND"),
    ]),
    ("R_ITERM", "10k termination set", "Resistor_SMD:R_0603", [
        ("1", "ITERM"), ("2", "GND"),
    ]),
    ("C_TMR", "100nF safety-timer", "Capacitor_SMD:C_0603", [
        ("1", "TMR"), ("2", "GND"),
    ]),
    ("J_BAT1", "universal sled AA/18650/LiSOCl2", "Connector_Battery:holder", [
        ("1", "VBAT_RAW"), ("2", "GND"), ("3", "NTC_BAT"),
    ]),
    ("R_NTC", "10k sled thermistor", "Resistor_SMD:R_0603", [
        ("1", "NTC_BAT"), ("2", "GND"),
    ]),
    ("R_ISET", "2.2k charge-current set", "Resistor_SMD:R_0603", [
        ("1", "ISET"), ("2", "GND"),
    ]),
    ("J_HARV", "harvest header", "Connector_PinHeader_2.54mm:1x02", [
        ("1", "HARV_IN"), ("2", "GND"),
    ]),
    ("D_HARV", "SS34 ideal-diode stand-in", "Diode_SMD:D_SMA", [
        ("1", "HARV_IN"), ("2", "VBAT_RAW"),
    ]),
    ("D_OR", "SS14 diode-OR", "Diode_SMD:D_SMA", [
        ("1", "VBAT_RAW"), ("2", "VIN"),
    ]),
    ("D_OR2", "SS14 diode-OR", "Diode_SMD:D_SMA", [
        ("1", "VSYS"), ("2", "VIN"),
    ]),
    ("F1", "polyfuse 0.75A", "Fuse:PTC_1206", [("1", "USB_5V"), ("2", "FUSED_IN")]),
    ("D3", "SMAJ5.0A rail TVS", "Diode_SMD:D_SMA", [("1", "FUSED_IN"), ("2", "GND")]),
    # TPS630252 = fixed-3V3 variant; RNC-14 pinout per TI datasheet §7
    # (verified): 1=L2 2=PGND 3=L1 4-6=VIN 7=VINA 8=EN 9=GND
    # 10=PFM/PWM(low=PFM) 11=FB(tie VOUT on fixed version) 12-14=VOUT
    ("U6", "TPS630252 buck-boost 2.5–12V→3V3",
     "Package_SON:DHVQFN-14-1EP_2.5x3mm_P0.5mm", [
        ("1", "SW2"), ("2", "GND"), ("3", "SW1"),
        ("4", "VIN"), ("5", "VIN"), ("6", "VIN"), ("7", "VIN"),
        ("8", "VIN"), ("9", "GND"), ("10", "GND"), ("11", "+3V3"),
        ("12", "+3V3"), ("13", "+3V3"), ("14", "+3V3"), ("15", "GND"),
    ]),
    ("L1", "2.2uH buck-boost inductor", "Inductor_SMD:L_1008", [
        ("1", "SW1"), ("2", "SW2"),
    ]),
    ("C_IN", "10uF input", "Capacitor_SMD:C_0805", [
        ("1", "VIN"), ("2", "GND"),
    ]),
    ("C_OUT", "22uF output", "Capacitor_SMD:C_0805", [
        ("1", "+3V3"), ("2", "GND"),
    ]),
    ("C_VCAP", "4.7uF U5 core", "Capacitor_SMD:C_0805", [
        ("1", "VCAP"), ("2", "GND"),
    ]),
    ("J_HEADS", "head gland harness", "Connector_PinHeader_2.54mm:2x06", [
        ("1", "HYDRO_IN"), ("2", "CTD_S_P"), ("3", "CTD_S_N"),
        ("4", "EMIT_DRV"), ("5", "+3V3"), ("6", "GND"),
        ("7", "MIC2_PRE"), ("8", "AUX_DET"), ("9", "+5V_PM"),
        ("10", "I2C_S3_SDA"), ("11", "I2C_S3_SCL"), ("12", "GND"),
    ]),
]

# ── emit (net2sch convention) ─────────────────────────────────────────
P = 2.54
BW = 34 * P
HDR = '(kicad_sch (version 20250114) (generator "gen_v2_sch")\n' \
      '\t(generator_version "9.0")\n\t(uuid "%s")\n\t(paper "A3")\n' \
      '\t(title_block (title "ecocell-v2 — bid platform (LP-MCU + S3 domains)") (company "living-resources") (rev "R0"))\n' \
      '\t(lib_symbols\n' % SHEET_UUID


def box_symbol(ref, value, fp, pins):
    n = len(pins)
    half = (n + 1) // 2
    h = max(half, n - half) * P * 2 + P * 4
    top = h / 2
    s = ['\t\t(symbol "gen:%s" (pin_numbers (hide yes)) (pin_names (offset 0.508) (hide yes))'
         ' (exclude_from_sim no) (in_bom yes) (on_board yes)'
         % re.sub(r'[^A-Za-z0-9_]', '_', ref)]
    s.append('\t\t\t(property "Reference" "%s" (at 0 %g 0) (effects (font (size 1.27 1.27))))'
             % (ref, top + P * 2))
    s.append('\t\t\t(property "Value" "%s" (at 0 %g 0) (effects (font (size 1.27 1.27))))'
             % (value.replace('"', "'"), top + P))
    s.append('\t\t\t(property "Footprint" "%s" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))' % fp)
    s.append('\t\t\t(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    s.append('\t\t\t(symbol "%s_0_1"' % re.sub(r'[^A-Za-z0-9_]', '_', ref))
    s.append('\t\t\t\t(rectangle (start %g %g) (end %g %g) (stroke (width 0.254) (type default)) (fill (type background)))'
             % (-BW / 2, top - P * 2, BW / 2, -top + P * 2))
    s.append('\t\t\t)')
    s.append('\t\t\t(symbol "%s_1_1"' % re.sub(r'[^A-Za-z0-9_]', '_', ref))
    for i, (pn, net) in enumerate(pins):
        left = i < half
        row = i if left else i - half
        side = -1 if left else 1
        px = side * (BW / 2 + P * 2)
        py = top - P * 3 - row * P * 2
        rot = 0 if left else 180
        s.append('\t\t\t\t(pin passive line (at %g %g %d) (length %g)'
                 ' (name "%s" (effects (font (size 0.9 0.9))))'
                 ' (number "%s" (effects (font (size 0.9 0.9)))))'
                 % (px, py, rot, P * 2, net.replace('"', "'"), pn))
    s.append('\t\t\t)')
    s.append('\t\t)')
    return '\n'.join(s), pins, half, top


cols, gap_x, gap_y = 5, 80 * P, 60 * P
body = [HDR]
instances, labels = [], []
for i, (ref, value, fp, pins) in enumerate(COMPS):
    sym, pins, half, top = box_symbol(ref, value, fp, pins)
    body.append(sym)
    cx = 40 * P + (i % cols) * gap_x
    cy = 40 * P + (i // cols) * gap_y
    lib_id = 'gen:' + re.sub(r'[^A-Za-z0-9_]', '_', ref)
    inst = ['\t(symbol (lib_id "%s") (at %g %g 0) (unit 1)'
            ' (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)'
            % (lib_id, cx, cy)]
    inst.append('\t\t(uuid "%s")' % U.uuid4())
    inst.append('\t\t(property "Reference" "%s" (at %g %g 0) (effects (font (size 1.27 1.27))))'
                % (ref, cx, cy + top + P * 2))
    inst.append('\t\t(property "Value" "%s" (at %g %g 0) (effects (font (size 1.27 1.27))))'
                % (value.replace('"', "'"), cx, cy + top + P))
    inst.append('\t\t(property "Footprint" "%s" (at %g %g 0) (effects (font (size 1.27 1.27)) (hide yes)))'
                % (fp, cx, cy))
    inst.append('\t\t(property "Datasheet" "~" (at %g %g 0) (effects (font (size 1.27 1.27)) (hide yes)))' % (cx, cy))
    for pn, _ in pins:
        inst.append('\t\t(pin "%s" (uuid "%s"))' % (pn, U.uuid4()))
    inst.append('\t\t(instances (project "ecocell-v2" (path "/%s" (reference "%s") (unit 1))))'
                % (SHEET_UUID, ref))
    inst.append('\t)')
    instances.append('\n'.join(inst))
    for j, (pn, net) in enumerate(pins):
        left = j < half
        row = j if left else j - half
        side = -1 if left else 1
        px = cx + side * (BW / 2 + P * 2)
        py = cy - (top - P * 3 - row * P * 2)
        rot = 180 if left else 0
        labels.append('\t(label "%s" (at %g %g %d) (fields_autoplaced yes)'
                      ' (effects (font (size 1.0 1.0)) (justify %s bottom))'
                      ' (uuid "%s"))'
                      % (net, px, py, rot, 'right' if left else 'left',
                         U.uuid4()))

body.append('\t)')
out = '\n'.join(body) + '\n' + '\n'.join(instances) + '\n' + \
    '\n'.join(labels) + '\n\t(sheet_instances (path "/" (page "1")))\n)\n'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w').write(out)
print('wrote', OUT, len(COMPS), 'components')
