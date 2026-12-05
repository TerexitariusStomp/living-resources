# Routing in progress — DO NOT FABRICATE from current state

Status as of 2026-12-04 21:25. The board file `ecocell-v3.kicad_pcb` is mid-reroute:
most camera-bus/USB/power copper was deliberately ripped for a clean-slate
freerouting pass. **A freerouting process is running in the background**
(nohup, log at `/tmp/fr8.log`) writing `/tmp/ecocell-v3.ses` when done.

## Next session — exact continuation steps

1. Check `tail /tmp/fr8.log` for "Auto-routing stage completed". If still
   running, wait. If machine rebooted, re-run:
   ```
   cd hardware/release/v3/electrical
   python3 /tmp/dsn_exp.py   # (recreate if gone: exports DSN via pcbnew)
   ~/.local/opt/freerouting-cli -de /tmp/ecocell-v3.dsn -do /tmp/ecocell-v3.ses \
     --router.optimizer.enabled=false --router.max_passes=150
   ```
   NOTE: `/tmp/dsn_exp.py`, `/tmp/endgame.py` may be gone after reboot — recreate
   from git history of this file or the tools/pcb/ scripts.
2. Import + finalize: `python3 /tmp/endgame.py` (imports SES, widens thin
   tracks to 0.15mm, refills zones, saves). Script content is trivial —
   see conversation summary or rewrite: ImportSpecctraSES, widen <0.145mm
   tracks, ZONE_FILLER fill, save.
3. Hand-route any stragglers with `tools/pcb/hand_route.py ecocell-v3.kicad_pcb`
   (auto mode). Historically unrouted: CAM_D6, CAM_D7, USB_DM — the QFN
   bottom-row corner x15.8-17.8. Six parallel vertical escapes (F layer,
   y18.45→24) are already laid and MUST be preserved — they are the structural
   fix that lets pins 21-26 escape the 0.4mm pitch pad ring.
4. Key insight for remaining failures: power rails (SYS_3V3, GND) must NOT
   cross horizontally on F at y22-24 in x14-21 — they wall off the escape
   channel. Route power on B or further south in that window.
5. When connectivity is 0: fix thin track, DRC, silkscreen (REF_FIXES in
   tools/pcb/route_v3.py), refill GND zones, rerun DRC, regenerate fab
   outputs with tools/pcb/export_v3_fab.py, update quote pack, commit.

## State notes

- Design rules relaxed to 0.127mm clearance / 0.15mm width (JLCPCB Economic
  capable) — confirmed reaching freerouting in DSN.
- freerouting optimizer MUST stay disabled (`--router.optimizer.enabled=false`)
  or runtime explodes to hours.
- The clean-slate re-route showed 0 violations vs ~90-111 with legacy copper —
  the violations were strangling every prior attempt. Progress: 135→10 unrouted
  in 20 passes before fallback cycling.
- Backup of pre-clean-slate board: `ecocell-v3.backup-preroute.kicad_pcb`
  in this directory (had everything except CAM_D6/D7/USB_DM routed, but with
  violation-heavy hand-routed copper).
- Quote pack for Economic PCBA is complete ($242.97/qty5) — see
  quote-pack/README.md — but DO NOT ORDER until routing+DRC are clean.
