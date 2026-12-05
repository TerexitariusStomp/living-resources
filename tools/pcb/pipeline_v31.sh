#!/bin/bash
ELEC=/home/shredder/Documents/living-resources/hardware/release/v3/electrical
TOOLS=/home/shredder/Documents/living-resources/tools/pcb
BOARD=$ELEC/ecocell-v3.kicad_pcb
cd $TOOLS
echo "=== stage 1: freerouting ==="
python3 - <<'PYEOF'
import pcbnew
b = pcbnew.LoadBoard("/home/shredder/Documents/living-resources/hardware/release/v3/electrical/ecocell-v3.kicad_pcb")
assert pcbnew.ExportSpecctraDSN(b, "/tmp/v31.dsn")
print("dsn ok")
PYEOF
~/.local/opt/freerouting-cli -de /tmp/v31.dsn -do /tmp/v31.ses --router.autorouter.max_passes=200 2>&1 | tail -20
echo "=== stage 2: import + heal loop ==="
python3 - <<'PYEOF'
import pcbnew
b = pcbnew.LoadBoard("/home/shredder/Documents/living-resources/hardware/release/v3/electrical/ecocell-v3.kicad_pcb")
assert pcbnew.ImportSpecctraSES(b, "/tmp/v31.ses")
pcbnew.SaveBoard("/home/shredder/Documents/living-resources/hardware/release/v3/electrical/ecocell-v3.kicad_pcb", b)
print("ses imported")
PYEOF
for i in 1 2 3 4 5 6 7 8; do
  echo "--- connect round $i ---"
  python3 connect.py $BOARD 2>&1 | tail -3
  python3 drc_clean.py $BOARD --rounds 3 2>&1 | tail -3
  UNCONN=$(kicad-cli pcb drc $BOARD -o /tmp/v31-drc.txt --format report 2>/dev/null; grep -o 'unconnected_items' /tmp/v31-drc.txt | wc -l)
  UC=$(grep -c 'unconnected' /tmp/v31-drc.txt 2>/dev/null || echo 0)
  echo "round $i done"
done
echo "=== stage 3: cleanup ==="
python3 dedup_copper.py $BOARD 2>&1 | tail -2
python3 leaf_trim.py $BOARD 2>&1 | tail -2
python3 noncopper_fix.py $BOARD 2>&1 | tail -2
echo "=== stage 4: zones + fill ==="
python3 - <<'PYEOF'
import pcbnew
BP="/home/shredder/Documents/living-resources/hardware/release/v3/electrical/ecocell-v3.kicad_pcb"
b = pcbnew.LoadBoard(BP)
# remove existing zones then re-add clean GND pours
for z in list(b.Zones()):
    b.Remove(z)
gnd = b.FindNet("GND")
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b)
    b.Add(z)
    z.SetNet(gnd)
    z.SetLayer(layer)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(pcbnew.FromMM(0.25))
    z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.2))
    z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetLocalClearance(pcbnew.FromMM(0.2))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetMinIslandArea(pcbnew.FromMM(2.0))
    o = z.Outline()
    o.NewOutline()
    for x, y in ((0.3, 0.3), (109.7, 0.3), (109.7, 79.7), (0.3, 79.7)):
        o.Append(pcbnew.VECTOR2I_MM(x, y))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(BP, b)
print("zones filled")
PYEOF
echo "=== stage 5: final DRC ==="
kicad-cli pcb drc $BOARD -o $ELEC/drc-report.txt --format report 2>&1 | tail -3
grep -E 'Found' $ELEC/drc-report.txt | tail -2
echo "=== stage 6: fab export ==="
python3 export_v3_fab.py 2>&1 | tail -8
echo "=== PIPELINE DONE ==="
