
## Routing-saga lessons (2026-12-05 evening session)

1. **The netclass was the whole ballgame.** gen_v3_pcb.py writes no net_class
   definitions into the .kicad_pcb, so ExportSpecctraDSN falls back to
   KiCad's compiled-in defaults: 0.2mm width / 0.2mm clearance. Every
   routing failure across all sessions traces to this — the router was
   fitting phantom fat copper through fine-pitch areas. Workaround applied:
   patch the exported .dsn text — default class to width 100 / clearance 100
   (µm), power class width 150 / clearance 100. Result: unrouted 110→10 in
   one stage, violations 46→5. PERMANENT FIX NEEDED: gen_v3_pcb.py should
   write the net_class block into the board file.
2. **hand_route.py is not trustworthy at scale.** Its A* collision model is
   fine but emission produces staircase micro-segments that violate
   clearance wholesale (499 violations, unaffected by ripping power nets).
   Even after removing the goal-cell exemption, new routes still violate.
   Do not use it for bulk routing — freerouting output + zones + connect.py
   for small hops only.
3. **Orphan copper is poison.** The oscillating converge loop left 539
   zero-pad fragment clusters that wall off channels while connecting
   nothing. strip_orphans.py now exists; run it before any re-route.
4. **freerouting writes the .ses only at final completion** — no
   intermediate snapshots. Killing a run loses everything. It auto-stops
   each strategy stage after sustained non-improvement, then cycles more
   strategies; best-ever across all is what's written.
5. **GND does not need track routing** — the F/B zone pours connect GND
   pads thermally. Strip GND copper before re-routing to free space;
   rebuild zones + stitch after.
6. **TPS63802 FB divider is 560k/100k** (Vref=0.5V — the 369k/82k design
   would have output 2.75V and brownout-looped every board).
