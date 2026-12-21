# Cost review: channel card 4 to 6 layers, 2026-12-21

**Superseded the same day by prices from JLCPCB's quote form: decision 238** (`docs/decisions/record/channel-card.md`). The bracket below was too high for larger orders.

Read-only question from the channel-card PCB session. Public JLCPCB pages only, read 2026-12-21. No quote form, no login.

## How the model prices the bare PCB
- `docs/costs/overheads.csv`: `pcb_channel_eur` = 7 EUR per board (4-layer, 33 x 318 mm, lead-free HASL, decision 204; **estimate, no JLCPCB quote**), `pcb_min_eur_per_design` = 15 EUR (5-piece minimum, estimate).
- `tools/costs.py` (line ~328): `max(15, 7 * boards)`. No production quantity exists: the model prices one order of N channel cards (4, 8, 16) at a flat 7 EUR each. 4 cards = 28 EUR, 16 cards = 112 EUR. Boards are independent rows (`pcb_master_eur`, `pcb_power_eur`, ...): nothing couples the master or other boards to the channel card's layer count.
- Estimate (2026-12-21): 4 ch total 1,018 EUR, PCBs 118 EUR; 8 ch 1,356; 16 ch 2,114 (PCBs 202). Channel card parts alone 245 EUR for 4 cards (about 61 per card); channel card with its PCB about 68 per card before JLCPCB set-up and loading fees.

## Public figures (read 2026-12-21)
| Item | 4-layer | 6-layer | Source |
|---|---|---|---|
| Board price | 70.6 USD/m2, 100 pcs of 100x100 mm, "basic parameters" (March 2024, discount article; a news item of 2026-08-03 says FR4 prices were adjusted, content not read) | no per-m2 or size price published; only promos: "5 pcs from 2 USD" (50x50 mm, ENIG), and "6-layer 100x100 mm from 35.1 USD (5 pcs)" vs "4-layer 100x100 mm from 7 USD" (promo) | jlcpcb.com/blog/special-discount-on-quality-4-layers-pcbs; jlcpcb.com/resources/6-layer-pcbs; jlcpcb.com/6-layer-pcb; search snippet of the 4-layer promo |
| Surface finish | HASL leaded, lead-free, ENIG, OSP | HASL not supported at 6+ layers: ENIG or OSP; ENIG 2u" stated "free of charge" on the 6-layer pages | jlcpcb.com/capabilities/Multilayer-PCB-Capabilities; jlcpcb.com/capabilities/Capabilities; jlcpcb.com/resources/6-layer-pcbs |
| Track/space | 0.09/0.09 mm at 1 oz (one multilayer table, not split by layer count); 0.15/0.15 at 2 oz | same | Multilayer capabilities |
| Vias | min hole/via 0.15/0.25 mm (preferred min hole 0.2 mm); "0.1 or 0.15 mm hole ... will cost more"; "0.2 mm hole with via diameter under 0.45 mm costs more" | same | Capabilities |
| Size limits | 663 x 593 mm | 656 x 586 mm; 6-layer page says 660 x 475 mm | capabilities pages |
| Size or aspect surcharge | none stated | none stated | capabilities pages |
| Assembly price vs layers | PCBA set-up/stencil are not listed per layer count; the 2024 offer groups 1-6 layers in one tier | same | jlcpcb.com/blog/free-assembly-for-1-6-layer-pcbs-and-discounts-on-8-20-layer-pcba |

Not found without the quote form: the real 5-piece price of a 318 x 33 mm board at 4 and 6 layers, in HASL or ENIG. The 4-layer area rate gives only about 0.74 USD/board of this 0.0105 m2 area (**estimate**, bulk rate); the 5-piece price is dominated by fixed engineering cost, which is unpublished. The model's 7 EUR is itself an estimate.

## Impact estimates (all **estimates**: no published 6-layer price for this size)
The only published ratio is the promo pair 35.1 / 7 = 5x on 100x100 mm (promos, unreliable for a long thin board). I bracket the 6-layer card at 1.5x, 2x, 3x the model's 7 EUR; the ENIG finish is free per the 6-layer pages, so no extra finish cost is added (a 4-layer board in ENIG, if HASL were dropped, is not priced by any public page I could read).

| 6-layer multiple of 7 EUR | extra per card | extra, 4-card prototype | % of 1,018 EUR (4 ch) | extra, 16-card console | % of 2,114 EUR (16 ch) |
|---|---|---|---|---|---|
| 1.5x (10.5 EUR) | +3.5 | +14 | 1.4 % | +56 | 2.6 % |
| 2x (14 EUR) | +7 | +28 | 2.8 % | +112 | 5.3 % |
| 3x (21 EUR) | +14 | +56 | 5.5 % | +224 | 10.6 % |
Against one channel card's own cost (about 68 EUR parts + PCB before fees): +5 % / +10 % / +21 %. Central guess 2x, +28 EUR for the prototype, **unverified**.

Assembly: no public sign that set-up, stencil or joint prices depend on 4 vs 6 layers; the model's JLCPCB fees stay unchanged (UNVERIFIED for the real quote).

## Alternative: 0.45/0.2 mm vias on 4 layers
The capabilities page says holes of 0.2 mm with a via diameter under 0.45 mm cost more, and 0.1/0.15 mm holes cost more. A 0.45 mm diameter via at 0.2 mm hole sits on the stated limit, so by the wording it is not in the surcharged class (UNVERIFIED: whether "under 0.45" excludes 0.45 itself, and the page gives no amount). Extra cost: 0 EUR by the published wording, amount of any surcharge unpublished. Annular ring 0.125 mm is below the 0.15 mm absolute minimum the multilayer page gives for PTH (1 oz): check before relying on it (the page's 0.15 mm figure is for PTH ring; vias may differ, UNVERIFIED). Decision 135 side: pure manufacturing choice, no audible effect.

## Questions for the user / notes
- 6 layers force ENIG or OSP: HASL is not available. The model assumes lead-free HASL; ENIG is stated free on the 6-layer pages. Check RoHS/solderability needs of hand-soldered through-hole parts on ENIG (no problem expected, UNVERIFIED).
- The master card and others are not forced to follow: the model has separate PCB rows per board.

## Prices to update (only after a real quote)
None added. `pcb_channel_eur` stays 7 EUR until the quote form gives 5-piece prices at 4 and 6 layers for 318 x 33 mm; the user can do this without an account on jlcpcb.com's quote page (it may require login to see prices: UNVERIFIED).

## Not checked
- Interactive quote prices (4/6 layer, HASL/ENIG, 5/10/50/100 pcs): not retrievable by the page reader.
- Content of the 2026-08-03 FR4 price adjustment news item.
- Whether JLCPCB PCBA charges extra for 6-layer boards in Standard two-sided assembly.
- 5, 10, 50, 100 board prices: no published figures for this size.
