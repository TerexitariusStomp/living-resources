#!/bin/bash
# endgame32.sh — post-freerouting finishing sequence for the v3.2 reroute.
ELEC=/home/shredder/Documents/living-resources/hardware/release/v3/electrical
TOOLS=/home/shredder/Documents/living-resources/tools/pcb
BOARD=$ELEC/ecocell-v3.kicad_pcb
cd $TOOLS

echo "=== import ses ==="
python3 - <<'PYEOF' 2>/dev/null
import pcbnew
b = pcbnew.LoadBoard('/tmp/reroute.kicad_pcb')
import os
assert pcbnew.ImportSpecctraSES(b, os.environ.get('SES','/tmp/v32.ses'))
pcbnew.SaveBoard('/tmp/rerouted.kicad_pcb', b)
print('ses imported')
PYEOF

echo "=== hand_route stragglers (3 rounds) ==="
cp /tmp/rerouted.kicad_pcb /tmp/endgame.kicad_pcb
for i in 1 2 3; do
  timeout 1200 python3 -u hand_route2.py /tmp/endgame.kicad_pcb 2>/dev/null | grep -E 'routed|NO PATH' | tail -5
  python3 strip_orphans.py /tmp/endgame.kicad_pcb 2>/dev/null | grep removed
done

echo "=== cleanup ==="
python3 dedup_copper.py /tmp/endgame.kicad_pcb 2>/dev/null | tail -1
python3 leaf_trim.py /tmp/endgame.kicad_pcb 2>/dev/null | tail -1
kicad-cli pcb drc --format json --output /tmp/noncopper-drc.json /tmp/endgame.kicad_pcb 2>/dev/null
python3 noncopper_fix.py /tmp/endgame.kicad_pcb /tmp/noncopper-drc.json 2>/dev/null | tail -1

echo "=== rebuild GND zones + fill ==="
python3 - <<'PYEOF' 2>/dev/null
import pcbnew
BP = '/tmp/endgame.kicad_pcb'
b = pcbnew.LoadBoard(BP)
for z in list(b.Zones()):
    b.Remove(z)
gnd = b.FindNet('GND')
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b)
    b.Add(z)
    z.SetNet(gnd)
    z.SetLayer(layer)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(pcbnew.FromMM(0.25))
    z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.2))
    z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetLocalClearance(pcbnew.FromMM(0.15))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetMinIslandArea(pcbnew.FromMM(2.0))
    o = z.Outline()
    o.NewOutline()
    # actual board outline bbox
    bb = b.GetBoardEdgesBoundingBox()
    x0, y0 = bb.GetLeft()/1e6 + 0.3, bb.GetTop()/1e6 + 0.3
    x1, y1 = bb.GetRight()/1e6 - 0.3, bb.GetBottom()/1e6 - 0.3
    for x, y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)):
        o.Append(pcbnew.VECTOR2I_MM(x, y))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(BP, b)
print('zones filled')
PYEOF

echo "=== gnd connectivity heal ==="
kicad-cli pcb drc --format json --output /tmp/pre-heal-drc.json /tmp/endgame.kicad_pcb 2>/dev/null
python3 gnd_heal.py /tmp/endgame.kicad_pcb /tmp/pre-heal-drc.json 2>/dev/null | tail -2 || echo "gnd_heal n/a"
python3 stitch_grid.py /tmp/endgame.kicad_pcb 2>/dev/null | tail -2 || echo "stitch n/a"
python3 - <<'PYEOF' 2>/dev/null
import pcbnew
BP = '/tmp/endgame.kicad_pcb'
b = pcbnew.LoadBoard(BP)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(BP, b)
print('zones refilled after heal')
PYEOF

echo "=== final DRC ==="
kicad-cli pcb drc /tmp/endgame.kicad_pcb -o /tmp/endgame-drc.txt --format report 2>/dev/null
grep -oE '\[[a-z_]+\]' /tmp/endgame-drc.txt | sort | uniq -c | sort -rn | head -8
echo "=== ENDGAME DONE ==="

echo "=== finalize: install board + fab export ==="
cp /tmp/endgame.kicad_pcb $BOARD
python3 export_v3_fab.py 2>&1 | tail -3
echo "=== fab zip ==="
ls -la $ELEC/ecocell-v3-fab.zip 2>/dev/null
