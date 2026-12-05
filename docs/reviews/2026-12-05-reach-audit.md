# REACH survey of the makers in `docs/parts.csv`, 2026-12-05

A first survey for decision 213 (invariant 11): which makers publish a REACH / SVHC statement, and which need an email. It is not the audit itself: that runs with the RoHS audit when the BOM is fixed, and records a `REACH:` source on every row.

**How far to trust this.** Three helper sub-agents searched the web by maker. Most entries rest on search-result summaries; few maker documents were opened and no per-part lookup was run. Treat every URL, date and list version below as a lead to check, not as a recorded source. Nothing here was copied into `parts.csv` except the one document on file (SSI, below), which the main session read itself.

## Counts

`parts.csv` has 263 rows: 148 with a named maker (45 makers), 115 without (standard passives and parts not chosen yet, sourced at BOM time as for RoHS, decision 122).

| Result | Makers |
|---|---|
| Document on file, recorded in `parts.csv` | 1 (Sound Semiconductor: 2 rows) |
| Public per-part lookup or list exists (parts not looked up yet) | 9 |
| Public general statement only (names no parts) | 11 |
| Nothing public found: email request | 11 |
| LCSC house brands: 1 public report read (BHFUSE), 2 with something on the maker's site, 4 nothing found, 6 not reachable | 13 |

## Document on file

| Maker | Parts | Source | Result |
|---|---|---|---|
| Sound Semiconductor | SX-IC-001 SSI2144SS-TU, SX-IC-002 SSI2162SS-TU | SGS test report CANEC25029425319, SGS-CSTC Guangzhou, 2025-12-03, lot 25J0288: the packaging house's SOP/SSOP families (0.635SSOP16 and SOP10 listed), screened against the 251 Candidate List substances published on and before 2025-11-05; via Electrokit 2026-10-13, in git-ignored `docs/rohs/` | all 251 at or below 0.1 %; read from the scan (pages 1 and 2) by the main session; same package reading as decision 164 |

Taiwan Alpha's declaration on file (`docs/rohs/`) is a RoHS II declaration by its title; the scan could not be read by machine in this session, so whether it mentions REACH is not checked.

## Public per-part lookup or list (run the lookup at BOM freeze)

| Maker | Rows | Where | Note |
|---|---|---|---|
| STMicroelectronics | 3 | st.com, Product environmental compliance, material declarations (IPC-1752 per part) | some ST declarations list an SVHC; our parts not looked up |
| Nexperia | 1 | nexperia.com chemical-content pages per part; general statement of January 2025 | 74HC14D not looked up |
| Panasonic | 3 | industry.panasonic.eu "REACH SVHC Positive List"; a product search for the SVHC confirmation report | list not read in full |
| Murata | 1 | murata.com, Support, Compliance, REACH: SVHC report and a list of products above 0.1 % | refers to the Candidate List of 2026-02-04 |
| Nichicon | 1 | nichicon.com SVHC reports by list version (247 of April 2025, 251 of December 2025) | names DBMC (CAS 119-47-1) in the rubber seal of chip, miniature and polymer types; UHE series not read |
| Bourns | 5 | bourns.com REACH letter with an SVHC chart (247 substances, 2025-01-22) | a model not on the chart is not known to contain an SVHC; chart not read |
| Omron | 1 | components.omron.com REACH search (reply sheet per part) | G6K-2F-Y not looked up |
| Molex | 6 | molex.com REACH information / product compliance (Contained, Not Contained, Not Reviewed per part) | expect lead in copper-alloy terminals; not looked up |
| Bivar | 1 | bivar.com/reach (blocked for the helper); per-part certificates also at Mouser | CR-104 not seen |

## Public general statement only

A general statement is a valid source under decision 213 (as decision 124 for RoHS) once it has been opened, dated and found to cover the part family.

| Maker | Rows | Where | Note |
|---|---|---|---|
| Texas Instruments | 9 | ti.com REACH articles statement (szzq087) and the environmental page | statement date not seen; whether the product pages give a per-part SVHC result was not checked |
| onsemi | 5 | onsemi.com REACH statement (Candidate List of 2025-11-05) | "no SVHC with the exception of ...": exceptions not read; an older report named lead and lead oxide in glass packages |
| Vishay | 5 | vishay.com/how/leadfree, "SVHC status by product family" | not opened |
| Analog Devices | 1 | analog.com REACH position statement, 2025-08-15, 250 substances | per-package declarations probably exist |
| Samsung Electro-Mechanics | 1 | samsungsem.com product stewardship certificates (SVHC 240, 250, 253) | |
| Kingbright | 3 | kingbrightusa.com certifications: REACH certificate, 253 SVHC as of 2026-02-04 | based on supplier surveys; names no parts |
| Würth Elektronik | 9 | we-online.com download centre, Material Compliance (statements for the 241 and 253 lists) | the WR-BHD datasheet says only "REACh: conform or declared"; expect lead in contacts; the WR-CAB cable not checked |
| Rean | 2 | Neutrik group general declaration (253 SVHC, 2026) covers NEUTRIK, REAN and CONTRIK; rean-connectors.com lists an older one (235, 2023-12-18) | NYS216, NYS230 not named |
| Neutrik | 1 | same declaration | one version names DBDPE (CAS 84852-53-9) at 0.6 % for some product; scope not seen. SX-CONN-001 is no longer used (decision 132) |
| Mean Well | 2 | meanwell.com REACH SVHC declaration (a 2025 file exists) | the 2025 file is said to name a PFHpA-related substance in a Mylar part of some models; which models is not verified |
| Wakefield Thermal | 1 | wakefieldthermal.com certifications: REACH statement, 2025-01-22, 247 substances | company-wide, based on supplier information |

## Nothing public found: email request

| Maker | Rows | Note |
|---|---|---|
| Taiwan Alpha | 14 | the largest group; ask with reference to the RoHS declaration already received (decision 124) |
| JST | 4 | only a 2018 policy on jst.co.uk: "no SVHC above 0.1 %, confirmed on request" |
| 3M | 3 | SX-WIRE-001 to -003 (3365 cable); a distributor field only (No SVHC, 2021); PVC plasticisers not checked. Dropped from the chain by decision 178: check whether the rows are still used |
| Kycon | 2 | |
| Adam Tech | 2 | |
| CW Industries | 1 | |
| Legion | 1 | LCSC listing only; its RoHS field is blank too |
| Alfa (Riga) | 1 | AS3046D: the RoHS declaration is also still open (ARCHITECTURE.md, open items): ask for both at once |
| THAT Corporation | 1 | SX-IC-014 THAT1646 is replaced by the DRV135UA (decision 125): no request needed if the row is retired |
| Taiyo Yuden | 1 | a part-number lookup for RoHS and REACH certificates is said to exist on the maker's site; not found by the helper |
| YAGEO | 1 | nothing found for RT0805 chip resistors; a contact address for REACH requests exists |
| Sound Semiconductor | (2) | nothing public, but the SGS report on file covers both parts |

## LCSC house brands

LCSC product pages carry RoHS documents only: three pages were opened (UNI-ROYAL C17414, an MDD diode, XKB PJ-301C) and none has a REACH or SVHC field or report. So these makers are reached through their own sites or by a request through LCSC support.

| Maker | Rows | Found | Result |
|---|---|---|---|
| BHFUSE | 1 | maker-hosted SGS report CANEC26001246402, 2026-01-20, PPTC SMD, names the BSMD series including BSMD1812; 251 substances (list up to 2025-11-05) | all at or below 0.1 %: public, covers the part (the only report a helper read) |
| UNI-ROYAL | 34 | uni-royal.cn download pages list REACH (253 substances) reports for fuse, thin-film and wire-wound resistors, a "lead RoHS exemption declaration" and chip-resistor Annex XVII reports | no thick-film chip REACH entry seen on the two list pages opened (three more not opened); PDFs not read. The largest group: check the remaining pages, then ask |
| MDD | 2 | microdiode.com environment page lists a REACH file | not opened, scope unknown |
| hongjiacheng | 6 | LCSC hosts an SGS RoHS report for its rectifier diodes; no REACH report found | request |
| Foshan NationStar | 1 | nationstar.com has no compliance page | request |
| KNSCHA | 1 | knscha.com shows ISO and safety certificates only | request |
| UTC | 1 | unisonic.com.tw has policy pages (not opened) and no REACH download | request |
| ROQANG | 2 | maker site not opened; a search snippet claims RoHS and REACH compliance | unknown |
| LUTE | 1 | maker site not opened; the LCSC brand page is said to claim REACH compliance | unknown |
| XKB Connection | 1 | maker site not reached | unknown |
| Hubei KENTO | 2 | no maker site found | unknown |
| Qingpu | 1 | no maker site found | unknown |
| BOCHEN | 1 | no maker site found | unknown |

"Request" means a helper looked at the maker's site and found nothing; "unknown" means no site was found or opened. For the unknown and request rows the practical route is one request to LCSC support naming the part numbers, or a part from a maker that publishes its statement where a fee-free alternative exists (decision 137).

## What to expect in the declarations

No part of ours was found declaring an SVHC against its own part number, but nothing was looked up per part either. Likely candidates when the lookups run:

- Lead (CAS 7439-92-1) in brass or copper-alloy contacts and bushings: jacks (Rean, Qingpu, XKB, Kycon), headers and terminals (Molex, Würth, JST, Adam Tech), pot shafts and bushings (Alpha, Bourns).
- Lead compounds in the glass of thick-film chip resistors and in some ceramics (UNI-ROYAL, YAGEO, Vishay), where the maker declares them.
- Rubber seals of electrolytic capacitors (Nichicon names DBMC in some series; check ROQANG, KNSCHA and Panasonic the same way).
- Flame retardants and plasticisers in plastics and cable insulation (the Neutrik and Mean Well statements each name one substance for some products; PVC flat cable).

Each of these is a "record and declare" case under decision 213, not a reason to change the part.

## Next steps

1. At BOM freeze, per board: run the per-part lookups, open and date the general statements, and write the `REACH:` notes. A stock-check style helper can do the lookups; the main session spot-checks.
2. Email requests to the makers with nothing public, Alpha first (14 rows). The user sends these; one request can ask for RoHS and REACH together where RoHS is also open (Alfa).
3. Add rows or notes for the non-electronic articles when they are chosen: bare PCBs (JLCPCB), solder, panels, knobs, enclosure parts, printed parts.
4. Before each production batch: compare the statement dates with the current Candidate List and renew the stale ones.
