#!/usr/bin/env python3
"""EcoCell v3.2 substitution surgery: J1 USB4105->HRO TYPE-C-31-M-12,
MK1 T5837->Knowles SPH0641LU4H-1. Copy-in/copy-out; validate with DRC
before installing. Dossier: hardware/release/v3/SUBSTITUTION-SURGERY.md
KiCad 10 format: pads carry (net "NAME") string-only."""
import re, sys, uuid as uuidmod

LIB = 'hardware/release/v3/lib.pretty/'

def find_block(text, start):
    depth = 0; j = start
    while True:
        if text[j] == '(': depth += 1
        elif text[j] == ')':
            depth -= 1
            if depth == 0: return start, j + 1
        j += 1

def find_footprint(pcb, ref):
    m = re.search(r'\(property "Reference" "%s"' % re.escape(ref), pcb)
    if not m: raise SystemExit('ref %s not found' % ref)
    start = pcb.rfind('(footprint ', 0, m.start())
    return find_block(pcb, start)

def regen_uuids(block):
    def repl(m): return '(uuid "%s")' % uuidmod.uuid4()
    return re.sub(r'\(uuid "[0-9a-f-]+"\)', repl, block)

def set_net(pad_block, net):
    """Insert or replace (net "X") inside a pad block."""
    if re.search(r'\(net "[^"]*"\)', pad_block):
        return re.sub(r'\(net "[^"]*"\)', '(net "%s")' % net, pad_block, count=1)
    # insert before the (uuid ...) of the pad
    return re.sub(r'(\n\s*\(uuid )', '\n\t\t\t(net "%s")\\1' % net, pad_block, count=1)

def build_footprint(libfile, ref, value, lcsc, at, netmap):
    """Create a board-level footprint block from a lib .kicad_mod."""
    lib = open(LIB + libfile).read()
    # strip outer wrapper: get inner content of the footprint block
    s, e = find_block(lib, lib.index('(footprint '))
    inner = lib[s:e - 1]  # exclude the lib footprint's own closing paren
    # capture lib name
    fpname = re.match(r'\(footprint "([^"]+)"', inner).group(1)
    body = inner[inner.index('\n'):]  # everything after the header line
    # remove lib-level properties block-by-block, we'll write our own
    out = []
    i = 0
    while i < len(body):
        if body.startswith('\n\t(property ', i) or body.startswith('\t(property ', i):
            st = body.index('(property ', i)
            _, ee = find_block(body, st)
            i = ee
        else:
            out.append(body[i]); i += 1
    body = ''.join(out)
    # remap nets in pads
    def pad_repl(m):
        blk = m.group(0)
        nm = re.match(r'\(pad "([^"]*)"', blk).group(1)
        if nm in netmap:
            blk = set_net(blk, netmap[nm])
        return blk
    # iterate pads with balanced parse
    res = []
    i = 0
    while i < len(body):
        if body.startswith('(pad ', i) or body.startswith('\t(pad ', i) or body.startswith('\n\t\t(pad ', i):
            st = body.index('(pad ', i)
            _, ee = find_block(body, st)
            blk = body[st:ee]
            nm = re.match(r'\(pad "([^"]*)"', blk).group(1)
            if nm in netmap:
                blk = set_net(blk, netmap[nm])
            res.append(body[i:st]); res.append(blk)
            i = ee
        else:
            res.append(body[i]); i += 1
    body = ''.join(res)
    props = (
        '\n\t\t(property "Reference" "%s"\n\t\t\t(at 0 -2.8 0)\n\t\t\t(layer "F.SilkS")\n\t\t\t(uuid "%s")\n\t\t\t(effects (font (size 1 1) (thickness 0.15)))\n\t\t)'
        '\n\t\t(property "Value" "%s"\n\t\t\t(at 0 2.8 0)\n\t\t\t(layer "F.Fab")\n\t\t\t(uuid "%s")\n\t\t\t(effects (font (size 1 1) (thickness 0.15)))\n\t\t)'
        '\n\t\t(property "LCSC Part" "%s"\n\t\t\t(at 0 0 0)\n\t\t\t(layer "F.Fab")\n\t\t\t(hide yes)\n\t\t\t(uuid "%s")\n\t\t\t(effects (font (size 1.27 1.27) (thickness 0.15)))\n\t\t)'
    ) % (ref, uuidmod.uuid4(), value, uuidmod.uuid4(), lcsc, uuidmod.uuid4())
    blk = '(footprint "EcoCell:%s"\n\t\t(layer "F.Cu")\n\t\t(uuid "%s")\n\t\t(at %s)%s%s\n\t)' % (
        fpname, uuidmod.uuid4(), at, props, body.rstrip())
    return regen_uuids(blk)

def surgery(in_pcb, out_pcb):
    pcb = open(in_pcb).read()
    # --- MK1: T5837 -> Knowles SPH0641LU4H-1, pos (20,56) rot 0
    mic_net = {'1': 'PDM_DATA', '2': 'GND', '3': 'GND', '4': 'PDM_CLK', '5': 'SENSOR_3V3'}
    newmic = build_footprint('Knowles_LGA-5_3.5x2.65mm.kicad_mod', 'MK1',
        'SPH0641LU4H-1 PDM mic (JLC substitute)', 'C2879853', '20 56', mic_net)
    s, e = find_footprint(pcb, 'MK1')
    pcb = pcb[:s] + newmic + pcb[e:]
    # --- J1: USB4105 -> HRO TYPE-C-31-M-12, pos (18,77.68) rot 0
    usb_net = {p: n for p, n in [
        ('A1','GND'),('A4','VIN_RAW'),('A5','CC1_RD'),('A6','USB_DP_CONN'),
        ('A7','USB_DM_CONN'),('A8','NC_J_USB_A8'),('A9','VIN_RAW'),('A12','GND'),
        ('B1','GND'),('B4','VIN_RAW'),('B5','CC2_RD'),('B6','USB_DP_CONN'),
        ('B7','USB_DM_CONN'),('B8','NC_J_USB_B8'),('B9','VIN_RAW'),('B12','GND'),
        ('SH','GND')]}
    newusb = build_footprint('USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod', 'J1',
        'TYPE-C-31-M-12 USB-C receptacle (JLC substitute)', 'C165948', '18 77.68', usb_net)
    s, e = find_footprint(pcb, 'J1')
    pcb = pcb[:s] + newusb + pcb[e:]
    open(out_pcb, 'w').write(pcb)
    print('surgery written:', out_pcb)
    print('NOTE: track stubs near old pads now dangle — run DRC, then rework')
    print('local stubs (mic: PDM_DATA/PDM_CLK/SENSOR_3V3; usb: all rows) and')
    print('refill zones before validating.')

if __name__ == '__main__':
    surgery(sys.argv[1], sys.argv[2])

# ---- zone rip-up extension (appended) ----
def ripup_zones(pcb):
    """Delete segments of surgery-net lists whose BOTH endpoints fall inside
    the surgery bounding boxes. Keeps trunks outside; freerouting reconnects."""
    zones = [
        # (xmin,ymin,xmax,ymax, nets)
        (17.5, 53.0, 23.5, 60.0, {'PDM_DATA','PDM_CLK','SENSOR_3V3','GND'}),
        (13.0, 70.5, 23.0, 76.0, {'USB_DP_CONN','USB_DM_CONN','CC1_RD','CC2_RD','VIN_RAW','GND'}),
    ]
    out = []
    i = 0; n = 0
    while True:
        m = re.search(r'\(segment\s', pcb[i:])
        if not m:
            out.append(pcb[i:]); break
        st = i + m.start()
        _, ee = find_block(pcb, st)
        blk = pcb[st:ee]
        mm = re.search(r'\(start ([\d.-]+) ([\d.-]+)\)\s*\(end ([\d.-]+) ([\d.-]+)\)', blk)
        nm = re.search(r'\(net "([^"]+)"\)', blk)
        x1,y1,x2,y2 = [float(mm.group(k)) for k in (1,2,3,4)]
        net = nm.group(1) if nm else ''
        kill = False
        for x0,y0,x3,y3,nets in zones:
            if net in nets and x0<=x1<=x3 and y0<=y1<=y3 and x0<=x2<=x3 and y0<=y2<=y3:
                kill = True; break
        if kill:
            n += 1
        else:
            out.append(pcb[i:ee])
        i = ee
    print('ripped segments:', n)
    return ''.join(out)

def surgery2(in_pcb, out_pcb):
    pcb = open(in_pcb).read()
    pcb = ripup_zones(pcb)
    open(out_pcb,'w').write(pcb)

if __name__ == '__main__' and len(sys.argv) > 3 and sys.argv[3] == 'ripup':
    surgery2(sys.argv[1], sys.argv[2])
