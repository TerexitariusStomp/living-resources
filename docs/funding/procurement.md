<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# Procurement pipeline — bids, prizes, and set-aside lanes

Revenue not debt: contracts are the cleanest money in the whole map.
This file tracks live opportunities, the standing saved-search setup,
and bid artifacts. Status key matches FUNDING.md.

## Live / triaged opportunities

| Notice | Agency | Due | Est. | Verdict |
|---|---|---|---|---|
| **PF260495TC — 96 Songmeter Mini (or equiv)** | WA WDFW | **Dec 8, 2026** | $51k + 1yr IDIQ tail | **Biddable** — IFB pulled from WEBS; draft quote at `forms/PF260495TC-quote-draft.md`; needs Tina's equiv + UBI answers, SWV number, photoable unit, unit-price decision |
| 140FF027Q0090 — chickadee acoustic analysis | US FWS | Dec 4, 2026 | $11.5k/501h | Marginal — PWS wants wildlife-biologist quals; quote viable only with a named bioacoustics partner before Dec 4 (CO: chelsea_devivo@ios.doi.gov; Q window already closed) |
| 1240BD27Q0008 — 523 mini recorders | USDA FS | closed Nov 16 | — | Recurs ~2×/yr → next ~mid-2027, v2 target |
| Space Force EM RFI (FA8810-26-RFI-EM) | USSF/SYD 810 | closed Feb 2026 | — | Program continues → watch for solicitation |
| VEDDER/DING USA — low-SWaP sensing | dual-use | cohort 1 closed | — | Watch cohort 2 |
| IID Salton Sea station O&M (SRFP-532 class) | IID | recurs | — | Register PlanetBids now |
| DC DOEE FY27 acoustic transmitters | DC DOEE | FY27 forecast | — | Forecast lane |
| MSU2026116 water network | Miss. State | Dec 9 | ~$200k+ | Integrator scope — plan-holders list requested 2026-11-22 (procurement@procurement.msstate.edu); sub-pitch to listed primes on reply |
| USM ocean buoys | USM | Dec 3 | — | Needs 3-yr references → 2028+ |
| CPW GPS ear tags | CO CPW | Dec 11 | — | Excluded: attach-to-animal |

## WDFW PF260495TC — bid decision package

Spec matrix outcome: meets ~95% of lines. **Deviations to file
("Describe Fully If Not As Specified"):**

1. Runtime: *"~150h continuous on 8×AA; 530h+ recorded audio across
   ~90-day duty-cycled deployment; unlimited on integrated 2W solar +
   Li-ion — no battery service trips."*
2. GPS: onboard UC6580/L76K fix stored to file metadata (GUANO) —
   exceeds phone-set location.
3. Config: BLE-serial config + SD `aru.json` file (vs vendor phone app).
4. Warranty: 2-yr advance-replacement offered.

**Draft question for coordinator — SENT 2026-11-22 to
tina.carollo@dfw.wa.gov from terexmaps@gmail.com:**
> Will WDFW consider an equivalent recorder meeting the acoustic
> specifications (16-bit PCM .wav, omni built-in mic, programmable
> schedules, SDXC, IP67) with documented deviations on battery runtime
> (duty-cycled/solar power architecture), location method (onboard GNSS
> fix vs phone-set), and configuration interface (BLE/SD-file vs
> companion app)?

**Process requirements:** ~~WEBS registration~~ **DONE 2026-11-22**
(Treetable LLC dba Temple Earth, FEIN on file; account verified —
login works, password changed; **16 commodity codes incl. 220-34 +
220-61, the exact codes WDFW coded this buy under**; all 39 WA
counties) · ~~Statewide Vendor Payment~~ **SUBMITTED via
DocuSign 2026-11-22** — OFM confirmation page rendered
(signing_complete); SWV number emails to terexmaps@gmail.com
in ~5–7 business days · optional direct-deposit form still
open (needs banking data, user decision) · WA UBI — **question sent to Tina 2026-11-22** (Q&A window
open to Dec 1) whether out-of-state vendor can leave it blank ·
9-page form — **drafted at `docs/funding/forms/PF260495TC-quote-draft.md`**
against the actual IFB (pulled from WEBS 2026-11-22) · literature +
photo (real unit, not render) · FOB destination freight in price ·
quote firm 60 days · delivery by Jan 29, 2027.

**Award-methodology caveat (from the IFB):** for buys ≤$150k WDFW
awards to the highest-ranked WA-certified small/veteran business if
one bids; a Colorado LLC is not a WA small business, so we must win
on lowest responsive responsible price outright.

## Standing setup (week 1 actions)

- **SAM.gov:** **DONE 2026-11-22** — new Login.gov account on
  terexmaps+samgov@gmail.com (old account's sole MFA factor was
  unrecoverable; account deletion initiated on the original address,
  completes after ~24h). New account MFA = SMS + backup codes (held
  off-repo). SAM.gov terms signed via emailed OTP; profile complete
  (Thomas Price; role request skipped — none needed for search).
  **10 saved searches, all with Notifications ON:** PSC 5835;
  NAICS 334310, 334513, 334220; keywords "acoustic recorder",
  "bio-acoustic", "autonomous recording unit", "air quality sensor",
  "environmental monitoring", "hydrophone". First-run hits checked —
  nothing new actionable (FS 523-unit notice still listed but offers
  closed Nov 16; Navy hydrophone line items are mil sonar parts).
- **State portals:** WA WEBS **REGISTERED + VERIFIED 2026-11-22**
  (login confirmed; commodity profile now covers 220-34/220-61 —
  the codes WA acoustic-recorder buys are posted under) ·
  CA Cal eProcure · IID PlanetBids **REGISTERED + VERIFIED
  2026-11-22** (portal 56032, dashboard live — "Welcome, Treetable
  LLC"; LLC + FEIN 86-1264694, 8 categories incl. 22000
  measuring/monitoring instruments, 72500/73000 radio-comm,
  80300 sound systems, 92600 environmental+ecological svcs,
  49300 env-science lab equip, 28700 electronic equip; Emergency
  Operations = No) · CO BidNet (VSS) · TX SmartBuy/ESBD.
  **Blocked 2026-11-22:** CA Cal eProcure — registration SPA
  (PeopleSoft-backed) renders facade inputs with no `name` attrs;
  the GET submit drops them → step 1 loops. Needs manual
  completion (~5 min) at
  `caleprocure.ca.gov/pages/BidderRegistration-BS3/bidder-registration-1.aspx`
  — FEIN 861264694, company Treetable LLC, URL templeearth.cc are
  the only step-1 fields.
  **CO BidNet Direct (RMEPS/SOVRA):** terexmaps@gmail.com already
  has an account (bid-invite mail since 2022) — password-recovery
  sent 2026-11-22; once in, update org to Treetable LLC + set
  bid categories.
  **TX ESBD/CMBL:** registration carries a **$70/yr fee** —
  user decision before we enroll.
- **Prizes:** usa.gov/challenges (Challenge.gov sunset Mar 2026) +
  per-agency pages (NOAA, DOI, USDA, EPA). 2026-11-22 sweep: EPA has
  no active challenges; Halt the Hitchhiker is phase-gated to Phase 1
  winners; ERDCWERX ERDC-2026-140 (nav-survey tech, closes Nov 23)
  is bathymetry scope — not a fit.
- **Teaming:** identify primes on turnkey awards; pitch node as
  acoustic/telemetry layer — 13 CFR 125.11 makes sub performance count
  as our past performance

## Two-device bid platform

`hardware/V2.md` — Land (all land bids) + Water (underwater/water-
quality) cover every found procurement class. Loaded cost ~$99–110;
bid $250 target / $150 floor vs incumbent $499–599. The product files:
- `firmware/node/wavaru.py` — GUANO+WAV ARU mode (the "Kaleidoscope-
  compatible" deliverable)
- `tools/bench/power_profile.py` — measured runtime → datasheet

## Bid rules

1. Never quote BOM as price — loaded cost + margin only.
2. Every "as specified" claim must trace to a measured number or a
   verified part rating.
3. Sub-first for past performance; prime only what we can provably ship.
4. No animal-attached products — the minimum-disruption rule outranks
   revenue.

## 2026-11-23 portal sweep (post-registration)

Swept every portal now accessible: WA WEBS all-codes (118 open) —
only PF260495TC fits; adjacent hits (acoustic-optical borehole
televiewer, patrol boat, landfill O&M) out of scope. IID PlanetBids
(197): nothing open in our categories — Salton Sea O&M recurs, keep
watching. BidNet national: MSU2026116 confirmed live (12 stations,
area-velocity flow + samplers + telemetry, closes Dec 9 — same
integrator/subcontract lane); WI Brown County RFQ-2818 env
monitoring is a 5-yr landfill *services* contract (labor+lab, not
devices) — screened out. SAM.gov: no active federal recorder/
monitoring notices beyond tracked (USGS 140G0226Q0149 sources-sought
closed Aug 24; FS 523-unit buy closed Nov 16). Cal eProcure + TX
ESBD searches non-functional for automation. Conclusion: WDFW bid +
MSU subcontract are the only live lanes this cycle.
