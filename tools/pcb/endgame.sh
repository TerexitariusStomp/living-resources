#!/bin/bash
ELEC=/home/shredder/Documents/living-resources/hardware/release/v3/electrical
TOOLS=/home/shredder/Documents/living-resources/tools/pcb
BOARD=$ELEC/ecocell-v3.kicad_pcb
cd $TOOLS
echo "=== relax board design rules to match fab (0.1 clearance/0.12 width) ==="
python3 - <<'PYEOF'
import pcbnew
BP="/home/shredder/Documents/living-resources/hardware/release/v3/electrical/ecocell-v3.kicad_pcb"
b = pcbnew.LoadBoard(BP)
ds = b.GetDesignSettings()
try:
    ds.m_TrackMinWidth = pcbnew.FromMM(0.12)
    ds.m_MinClearance = pcbnew.FromMM(0.1)
    ds.m_HoleClearance = pcbnew.FromMM(0.1)
except Exception as e: print('rule set err', e)
pcbnew.SaveBoard(BP, b)
print("rules relaxed")
PYEOF
echo "=== convergence loop ==="
for i in 1 2 3 4 5 6 7 8 9 10; do
  echo "--- round $i ---"
  python3 connect.py $BOARD 2>&1 | tail -1
  python3 drc_clean.py $BOARD --rounds 2 2>&1 | tail -1
  kicad-cli pcb drc $BOARD -o /tmp/eg-drc.txt --format report 2>/dev/null >/dev/null
  UC=$(grep -c 'unconnected_items' /tmp/eg-drc.txt 2>/dev/null)
  CL=$(grep -c '\[clearance\]' /tmp/eg-drc.txt 2>/dev/null)
  echo "round $i: unconnected=$UC clearance=$CL"
  [ "$UC" = "0" ] && [ "$CL" = "0" ] && echo CONVERGED && break
done
echo "=== cosmetic passes ==="
python3 dedup_copper.py $BOARD 2>&1 | tail -1
python3 leaf_trim.py $BOARD 2>&1 | tail -1
python3 noncopper_fix.py $BOARD 2>&1 | tail -1
echo "=== zones refill ==="
python3 - <<'PYEOF'
import pcbnew
BP="/home/shredder/Documents/living-resources/hardware/release/v3/electrical/ecocell-v3.kicad_pcb"
b = pcbnew.LoadBoard(BP)
for z in list(b.Zones()):
    b.Remove(z)
gnd = b.FindNet("GND")
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b)
    b.Add(z)
    z.SetNet(gnd); z.SetLayer(layer)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(pcbnew.FromMM(0.25))
    z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.2))
    z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetLocalClearance(pcbnew.FromMM(0.2))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetMinIslandArea(pcbnew.FromMM(2.0))
    o = z.Outline(); o.NewOutline()
    for x, y in ((0.3,0.3),(109.7,0.3),(109.7,79.7),(0.3,79.7)):
        o.Append(pcbnew.VECTOR2I_MM(x,y))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(BP, b)
print("zones filled")
PYEOF
echo "=== final drc ==="
kicad-cli pcb drc $BOARD -o $ELEC/drc-report.txt --format report 2>/dev/null >/dev/null
grep -oE '\[[a-z_]+\]' $ELEC/drc-report.txt | sort | uniq -c | sort -rn | head -8
echo "=== fab export ==="
python3 export_v3_fab.py 2>&1 | tail -5
echo "=== ENDGAME DONE ==="
