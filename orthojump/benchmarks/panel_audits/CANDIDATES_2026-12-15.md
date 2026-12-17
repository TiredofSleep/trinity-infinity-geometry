# Candidates: published blood panels that meet the qualifying rule (15 December 2026)

Registered in [PREREG_2026-12-15_published_panels.md](PREREG_2026-12-15_published_panels.md) (f456bbe; amended in
3469764 and 08b585b). A Claude Code subagent ran the search on 15 December 2026, after the registration and both
amendments were committed. Its report is below, verbatim apart from line wrapping and heading levels; "I" in it is
the search agent. Nothing has been drawn, and no count has been read.

## What the search found

- **40 panels meet the rule under the readings fixed below: 31 OMIPs and 9 standard tubes** (EuroFlow 4, HIPC 1,
  the ONE Study 4). 148 panels were examined in all, each with its reason (tables A1 to A3).
- The four ONE Study lists were rebuilt from gating captions, and two more panels depend on supplementary files.
  Until those files are read, all six are out of the draw (see "Rows that wait on a supplement"). They were read
  on 16 December 2026: the ONE Study rows qualify, and the other two stay out (see "The supplements, read").

## Checks (Claude Code, 15 December 2026)

- The search's count script (counting by channel) was re-run. It gives 40 panels, each with at least 80% of its
  markers matched and between 4 and 40 matched markers.
- The 26 antigens the script marks as absent from Hao were checked against Hao's 228 antibody names, by CD number
  and by alias (CXCR3 = CD183, CCR7 = CD197, NKG2A = CD159a, and so on). None is present. CD64, which the script
  matches, is present.
- OMIP-036's reagent table was read on its PMC page. It lists 16 reagents including the viability dye, which gives
  15 countable channels, as the report says.

## Readings fixed before the draw

Each reading follows the HIPC audit's precedent or the registration's wording. None was chosen by looking at which
panels it would bring into the draw; the draw has not been run.

- **C1. A lineage total counts as one population (admitted).** The HIPC audit used unions of Hao labels as classes
  (cDC = cDC1 + cDC2; CD4 memory = TCM + TEM + CTL). 11 panels depend on this reading.
- **C2. "CD4+ T" named beside Treg means the CD4 cells that are not Treg (admitted).** The HIPC Treg-tube audit did
  the same. 2 panels depend on this reading.
- **C3. Blood must be a sample the panel was designed for.** The six panels designed for blood and other samples are
  admitted. OMIP-070, OMIP-110 and OMIP-117 are not: in each, blood is only a comparator or a minor sample.
- **C4. Tetramers and probes never match.** R3 matches antibodies. A CD1d tetramer is a different reagent from the
  6B11 antibody, even where both find iNKT cells.
- **C6. A panel is read in its routine configuration.** OMIP-043's PE channel carries Ki-67, an intracellular
  marker, so OMIP-043 is out.
- **C7. The populations are the ones the publication names.** OMIP-050 names T cells, Treg, activated T cells and
  CD103+ resident T cells. CD4 and CD8 appear only as markers, so OMIP-050 is out.
- **C13. Unswitched memory B cells map to B intermediate**, as in the HIPC B-tube audit.
- **C16. EuroFlow's tubes for diagnosing neoplasms are out.** Their job is to find malignant cells, and Hao's
  healthy donors have none.

## Rows that wait on a supplement

For three publications, the full panel is given only in a supplementary file. Downloading those files needs the
author's permission. Until they are read, these rows are out of the draw. Once read, they are settled by the same
rules, before the draw.

| Row | What the supplement settles | File (on PMC) | If read |
|---|---|---|---|
| ONE Study ONE 01, 02, 05, 06 | Each panel's full antibody list. The captions show ONE 02 with 6 of up to 9 colours. | Streitz 2013, Additional file 1 ("Panel matrix ... all antibodies with clone ID and fluorochrome conjugate"): `2047-1440-2-17-S1.pdf`, 281.4 KB | Each panel is re-scored on its listed antibodies. |
| OMIP-036 | Whether CTLA-4 (clone BNI3) was stained on the cell surface (EC) or inside fixed cells (IC) | Online Table 2, in `NIHMS854465-supplement-supplement_1.pdf`, 3.4 MB | EC: 12/15 = 80.0%, and R5 is then read from the main text. IC: out. |
| OMIP-102, 45-colour version | Which 5 markers the 45-colour version drops | Online Figure 14, in `NIHMS1984062-supplement-Supinfo.docx`, 11.4 MB | In only if at least 4 of the 5 dropped markers match Hao (R4 allows at most 40 matched). |

If none of the three files is read, n = 36, and indices 0 to 35 in section B are final.

## The supplements, read (16 December 2026)

The author downloaded the three files in their own browser on 16 December 2026. Automated requests had met a
reCAPTCHA page at PubMed Central and a refusal at Europe PMC, and were not pursued. Each file was kept in its own
folder outside the repository and read as data.

| File | Bytes | SHA-256 |
|---|---|---|
| `2047-1440-2-17-S1.pdf` (Streitz 2013, Additional file 1) | 288,114 | `f94cb4437e5fb5a5dc36cdeb37f50ccb748754d2613265c5c593b49414e0dba0` |
| `NIHMS854465-supplement-supplement_1.pdf` (OMIP-036) | 3,606,320 | `44b0c01b20c7581a88f94dc78a67fa9eb62e48d5b47c10455216fe87016b06c8` |
| `NIHMS1984062-supplement-Supinfo.docx` (OMIP-102) | 11,921,619 | `605504c0d838bfac06aad50528f9a96e370a92f4aac87c267b9f1a8e1d61ee0b` |

- **The ONE Study (Supplementary Figure 1, the panel matrix).**
  - The matrix confirms the rebuilt lists, with one correction: ONE 02 also carries CD45RO (clone UCHL1, on ECD). So
    ONE 02 has 7 markers, all of them in Hao (7/7), and it still qualifies.
  - ONE 01, ONE 05 and ONE 06 have exactly the lists given in section B. ONE 06's lineage channel is anti-CD3, -CD14,
    -CD19, -CD20 and -CD56 (Streitz 2013, main text), all of them in Hao.
  - ONE 03 and ONE 04 were also rebuilt from captions. Both have the 9 markers the report lists. ONE 03 still fails
    R5, and ONE 04 still fails R3 (7/9 = 77.8%: CCR7 and CD62L are not in Hao).
  - The four ONE Study rows are no longer provisional.
- **OMIP-036 (Online Table 2).** CTLA-4 (BNI3, PE-CF594) is marked "IC": stained inside the cell after fixation and
  permeabilization. The text says the "Antibody against CTLA-4 required intracellular staining". So OMIP-036 stays
  out, at 11/15 = 73.3%.
- **OMIP-102, 45-colour version (Online Figure 14 and the text beside it).**
  - The 45-colour version omits IgM, IgG, CD40, CXCR3 and KLRG1. Two of these (IgM and CD40) are in Hao.
  - So 42 of its 44 countable markers match, which is above R4's limit of 40. It stays out.
  - The figure's list of the 45 markers names IgM where the figure's own plot shows IgD. Both are in Hao, so the count
    is the same either way.

**The final list: n = 40.** It is indices 0 to 39 in section B, with ONE 02's marker list as corrected above.

## If a drawn panel fails on closer reading

The mapping step (registration, step 4) reads each drawn panel's publication again, before any count is read. If a
drawn panel turns out not to meet the rule, the reason is recorded here and the panel is replaced. The k-th
replacement (k = 1, 2, ...) is `numpy.random.default_rng(20261215 + k).choice(remaining)`, where `remaining` is the
sorted list of indices not yet drawn.

## The draw (16 December 2026)

The author confirmed the wording of their bets (Amendment 2) on 16 December 2026: "yes, run the draw". The draw was
then run once, with `draw_2026-12-15.py`, which reads section B of this file and checks the order rule first:

```
python -I draw_2026-12-15.py CANDIDATES_2026-12-15.md
numpy 2.5.5; n = 40; drawn indices, in draw order: [3, 27, 35, 19, 12, 33]
```

| Index | Panel | Publication |
|---|---|---|
| 3 | OMIP-015 | Mahnke 2013, Cytometry A 83:179-181, https://doi.org/10.1002/cyto.a.22230 |
| 27 | OMIP-094 | Pierzchalski 2023, Cytometry A 103:695-702, https://doi.org/10.1002/cyto.a.24766 |
| 35 | HIPC T cell tube | Maecker 2012, Nat Rev Immunol 12:191-200, https://doi.org/10.1038/nri3158; Finak 2016, Sci Rep 6:20686, https://doi.org/10.1038/srep20686 |
| 19 | OMIP-064 | Hertoghs 2020, Cytometry A 97:1019-1023, https://doi.org/10.1002/cyto.a.24031 |
| 12 | OMIP-037 | Belkina 2017, Cytometry A 91:175-179, https://doi.org/10.1002/cyto.a.22983 |
| 33 | EuroFlow SCID-RTE tube | van Dongen 2019, Front Immunol 10:1271, https://doi.org/10.3389/fimmu.2019.01271 |

Next (registration, step 4): each drawn panel's publication is read again, and its mapping tables (markers to Hao
antibodies, named populations to Hao labels) are committed before any count is read.

**Step 4, done (16 December 2026):** the publications read again in [REREAD_2026-12-16.md](REREAD_2026-12-16.md)
(three of six reached; the author chose the search's reading for the three Wiley-only papers), and the mapping
tables in [MAPPING_2026-12-16.md](MAPPING_2026-12-16.md), from `panel_maps.py`.

## The search report (verbatim)

**Result.** 40 panels qualify under my primary reading: 31 OMIPs and 9 standard tubes. The qualifying list, in draw
order with 0-based indices, is:

- **OMIPs.** 0 = 003, 1 = 004, 2 = 013, 3 = 015, 4 = 018, 5 = 020, 6 = 023, 7 = 024, 8 = 029, 9 = 030, 10 = 033, 11 =
  034, 12 = 037, 13 = 042, 14 = 044, 15 = 046, 16 = 053 BTREG, 17 = 058, 18 = 062, 19 = 064, 20 = 069, 21 = 071, 22 =
  077, 23 = 078, 24 = 084, 25 = 087, 26 = 090, 27 = 094, 28 = 099, 29 = 109, 30 = 112.
- **Standards.** These are sorted with Python `sorted()` on the exact names shown: 31 = EuroFlow PIDOT, 32 = EuroFlow
  Pre-GC B-cell tube, 33 = EuroFlow SCID-RTE tube, 34 = EuroFlow T-cell subset tube, 35 = HIPC T cell tube, 36 = ONE
  Study ONE 01, 37 = ONE Study ONE 02, 38 = ONE Study ONE 05, 39 = ONE Study ONE 06.

**Readings that would change the count.**
- The four ONE Study rows are provisional, because their marker lists were rebuilt from figure captions. Without them, n
  = 36 and indices 0–35 stay the same.
- Several other readings in section C also change n. They should be fixed before the draw.

**What I did not do.**
- I did not draw.
- I did not download any dataset or supplement.
- I did not write to the repo.

**Sources.**
- PubMed / E-utilities, Crossref, PMC full texts, and journal article pages.
- Wiley's search page returned a Cloudflare challenge. I did not try to get past it; its article pages loaded normally.
- No OMIP numbered 122 or higher exists (checked 2026-12-15).

**Conventions** (details in C).
- **R3 counting.**
  - Each stacked or dump channel counts as one marker. It matches only if every antibody in it matches.
  - Counts by antibody are given as well. No verdict changes between the two counts.
  - Biotin plus streptavidin counts as one marker. A duplicate antigen counts once.
  - Intracellular markers ("ic") never match and stay in the denominator.
- **R5 mapping.**
  - Populations map to one Hao label or to a union of labels, following the HIPC audit precedent (cDC = cDC1+cDC2; CD4
    memory = TCM+TEM+CTL; Lineage+).
  - A gating parent is not counted on top of its own named children. Unnamed remainders do not count.
  - These populations do not map: subsets finer than a Hao label (Th, Tfh, TSCM, TEMRA/TD, RTE, intermediate monocytes,
    iNKT/NKT, Vδ/Vγ subsets, transitional B, CD21low), granulocytes and CECs.
- **Tags.**
  - [U]: passes R5 only because lineage totals count as unions.
  - [C]: also needs "CD4+ T" read as the CD4 complement of Treg.
  - [P]: provisional (ONE Study lists rebuilt from captions).
- **Cell markers.** "n/e" means R5 was not evaluated because an earlier rule failed; "-" means not computed.
- **Journals and DOIs.** All OMIPs are in Cytometry Part A ("Cytom A"). DOI links are given as https://doi.org/<doi>.

### (A) Every panel examined

#### A1. OMIPs where marker matching or populations were evaluated
| ID | Citation | Sample | Countable | Matched | Unmatched | Populations -> Hao | Qualifies |
|---|---|---|---|---|---|---|---|
| OMIP-001 | Mahnke 2010, Cytom A 77:819-20, https://doi.org/10.1002/cyto.a.20944 | human PBMC, stimulated | 14 | 10/14=71.4% | IFNg, IL-2, TNF (ic); CCR7 | n/e | NO (R3) |
| OMIP-002 | Chattopadhyay 2010, Cytom A 77:821-2, https://doi.org/10.1002/cyto.a.20945 | human PBMC | 14 | 9/14=64.3% | 4 pMHC multimers; CCR7 | n/e | NO (R3) |
| OMIP-003 | Wei 2011, Cytom A 79:894-6, https://doi.org/10.1002/cyto.a.21112 | PBMC (+BM, tonsil MNC) | 11 | 9/11=81.8% | CXCR3; 9G4 idiotype | naive B->B naive; memory B->B memory; plasmablasts->Plasmablast | YES |
| OMIP-004 | Biancotto 2012, Cytom A 81:15-6, https://doi.org/10.1002/cyto.a.21158 | PBMC, ACK-lysed blood | 14 | 12/14=85.7% | CCR7; FoxP3 (ic) | Treg->Treg; naive CD4->CD4 Naive; naive CD8->CD8 Naive (+CD4/CD8 unions) | YES |
| OMIP-006 | Murdoch 2012, Cytom A 81:281-3, https://doi.org/10.1002/cyto.a.22024 | human PBMC | 8 | 6/8=75% | FoxP3, Helios (ic) | n/e | NO (R3) |
| OMIP-007 | Eller 2012, Cytom A 81:447-9, https://doi.org/10.1002/cyto.a.22033 | human PBMC | 12 | 10/12=83.3% | a4b7 (Act-1); CD62L | CD56bright->NK_CD56bright; CD56dim->NK (2 only) | NO (R5) |
| OMIP-008 | Zuleger 2012, Cytom A 81:450-2, https://doi.org/10.1002/cyto.a.22035 | human PBMC, ICS | 10 | 4/10=40% | mostly ic cytokines (not itemized) | n/e | NO (R3) |
| OMIP-009 | Lamoreaux 2012, Cytom A 81:362-3, https://doi.org/10.1002/cyto.a.22042 | human PBMC, ICS | 9 | 5/9=55.6% | mostly ic cytokines (not itemized) | n/e | NO (R3) |
| OMIP-010 | Preijers 2012, Cytom A 81:453-5, https://doi.org/10.1002/cyto.a.22056 | CSF, BM, PB (leukemia/lymphoma dx) | 15 | 10/15=66.7% | kappa, lambda, CD7, CD10, CD33 | n/e | NO (R2, R3) |
| OMIP-011 | Lachmann 2012, Cytom A 81:549-51, https://doi.org/10.1002/cyto.a.22071 | human PB | 6 | 6/6=100% | none | circulating endothelial cells (no Hao label) | NO (R5) |
| OMIP-012 | Long 2012, Cytom A 81:646-8, https://doi.org/10.1002/cyto.a.22074 | humanized-mouse blood/spleen | 9 | 8/9=88.9% | mouse CD45 | n/e | NO (R2) |
| OMIP-013 | Mahnke 2012, Cytom A 81:935-6, https://doi.org/10.1002/cyto.a.22201 | PBMC | 12 | 11/12=91.7% | CCR7 | CD4/CD8 TNV->CD4/CD8 Naive; TCM->TCM; TTM, TEM->TEM (TSCM, TTE, RTE unmapped) | YES |
| OMIP-014 | De Rosa 2012, Cytom A 81:1019-21, https://doi.org/10.1002/cyto.a.22218 | human PBMC, ICS | 11 | 4/11=36.4% | mostly ic cytokines (not itemized) | n/e | NO (R3) |
| OMIP-015 | Mahnke 2013, Cytom A 83:179-81, https://doi.org/10.1002/cyto.a.22230 | PBMC | 12 | 12/12=100% | none | Treg->Treg; CD4+ T (read as CD4 complement of Treg), CD8+ T (unions) | YES [U][C] |
| OMIP-016 | Guenounou 2013, Cytom A 83:182-4, https://doi.org/10.1002/cyto.a.22233 | macaque + human PBMC, ICS | 9 | 4/9=44% | mostly ic cytokines (not itemized) | n/e | NO (R3) |
| OMIP-017 | Mahnke 2013, Cytom A 83:439-40, https://doi.org/10.1002/cyto.a.22269 | PBMC | 12 | 10/12=83.3% | CXCR3; CCR7 | Tfh, Th1, Th2, Th9, Th17, Th17/Th1, Th22 unmapped; only CD4 T maps | NO (R5) |
| OMIP-018 | Brodie 2013, Cytom A 83:530-2, https://doi.org/10.1002/cyto.a.22278 | fresh PBMC | 14 | 12/14=85.7% | CCR7; CXCR3 | CD4 naive->CD4 Naive; TCM->CD4 TCM; TEM->CD4 TEM (Th subsets unmapped) | YES |
| OMIP-019 | Mahnke 2013, Cytom A 83:676-8, https://doi.org/10.1002/cyto.a.22326 | PBMC | 13 | 10/13=76.9% (lenient 11/13=84.6%) | CD1d-PBS57 multimer; Vd1; CCR7 | HSC->HSPC; classical T (union); Vg9/Vd subsets, iNKT unmapped | NO (R3; R5 would also fail) |
| OMIP-020 | Wistuba-Hamprecht 2014, Cytom A 85:522-4, https://doi.org/10.1002/cyto.a.22470 | PBMC | 10 | 9/10=90% | Vd1 | gd T (Vd1+, Vd2+, Vd1-Vd2-)->gdT; CD4+ T, CD8+ T (unions) | YES [U] |
| OMIP-021 | Gherardin 2014, Cytom A 85:573-5, https://doi.org/10.1002/cyto.a.22475 | PBMC | 13 | 10/13=76.9% (lenient 11/13=84.6%) | CD8b; CCR7; CD1d tetramer | gd T->gdT; MAIT->MAIT; memory subsets->CD4/CD8 Naive/TCM/TEM; NKT unmapped | NO (R3 strict; lenient reading qualifies) |
| OMIP-022 | Graves 2014, Cytom A 85:576-9, https://doi.org/10.1002/cyto.a.22478 | human PBMC, ICS | 13 | 6/13=46% | mostly ic (not itemized) | n/e | NO (R3) |
| OMIP-023 | Bocsi 2014, Cytom A 85:781-4, https://doi.org/10.1002/cyto.a.22505 | RBC-lysed fresh whole blood | 10 ch / 13 ab | 10/10=100% (13/13 ab) | none | classical->CD14 Mono; non-classical->CD16 Mono; CD25+CD127lo Treg->Treg; T, B, NK unions; intermediate mono, granulocytes, NKT unmapped | YES |
| OMIP-024 | Moncunill 2014, Cytom A 85:995-8, https://doi.org/10.1002/cyto.a.22580 | cryopreserved PBMC | 17 | 15/17=88.2% | CCR7; NKG2C | classical->CD14 Mono; non-classical->CD16 Mono; gd->gdT; Treg->Treg; CD4/CD8 unions | YES |
| OMIP-025 | Moncunill 2015, Cytom A 87:289-92, https://doi.org/10.1002/cyto.a.22590 | human PBMC, ICS | 15 | 8/15=53% | mostly ic (not itemized) | n/e | NO (R3) |
| OMIP-027 | Costanzo 2015, Cytom A 87:803-5, https://doi.org/10.1002/cyto.a.22719 | human PBMC, NK function (ICS) | 12 | 7/12=58% | mostly ic (not itemized) | n/e | NO (R3) |
| OMIP-029 | Mahnke 2015, Cytom A 87:986-8, https://doi.org/10.1002/cyto.a.22728 | PBMC | 12 | 10/12=83.3% | CD62L; CCR7 | NK cells, CD4+ T, CD8+ T (all unions) | YES [U] |
| OMIP-030 | Wingender 2015, Cytom A 87:1067-9, https://doi.org/10.1002/cyto.a.22788 | fresh/cryopreserved PBMC | 16 | 13/16=81.3% | CCR7; CXCR3; Ki-67 (ic) | Treg->Treg; mNKT/MAIT surrogate (CD161-based)->MAIT (flag); CD4+ T, CD8+ T (unions); Th subsets unmapped | YES [U] |
| OMIP-033 | Brodie 2016, Cytom A 89:629-32, https://doi.org/10.1002/cyto.a.22889 | fresh CSF + fresh whole blood | 13 | 12/13=92.3% | CCR7 | CD4/CD8 naive, CM, EM->Naive/TCM/TEM; naive/memory B->B naive/B memory; plasma cells->Plasmablast | YES |
| OMIP-034 | Baumgart 2017, Cytom A 91:34-38, https://doi.org/10.1002/cyto.a.22894 | whole-blood leukocytes, PBMC (CyTOF) | 27 | 26/27=96.3% | CCR7 | CD27-IgD+ B->B naive; memory B->B memory; plasmablasts->Plasmablast; CD56+CD16+->NK; CD56++->NK_CD56bright; CD14++->CD14 Mono; CD16+->CD16 Mono; pDC->pDC; CD1c+ mDC->cDC2; granulocytes unmapped | YES |
| OMIP-036 | Healy 2016, Cytom A 89:889-892, https://doi.org/10.1002/cyto.a.22938 | human PBMC | 15 | 11/15=73.3% | CCR7; KLRG1; CD160; CTLA-4 (ic) | n/e | NO (R3) |
| OMIP-037 | Belkina 2017, Cytom A 91:175-179, https://doi.org/10.1002/cyto.a.22983 | PBMC ("immune cells") | 16 | 13/16=81.3% (lenient 14/16) | CD160; Va24 (clone C15); CD1d-PBS57 tetramer | gd T->gdT; Treg (Fig. 1E)->Treg; NK, CD4+ T, CD8+ T (unions); iNKT unmapped | YES [U] |
| OMIP-038 | Smolen 2017, Cytom A 91:966-968, https://doi.org/10.1002/cyto.a.23109 | whole blood, ICS | 13 | 8/13=61.5% | mostly ic cytokines (not itemized) | n/e | NO (R3) |
| OMIP-039 | Hammer 2017, Cytom A 91:997-1000, https://doi.org/10.1002/cyto.a.23168 | human PBMC | 11 | 6/11=54.5% | not itemized | n/e | NO (R3) |
| OMIP-042 | Staser 2018, Cytom A 93:186-189, https://doi.org/10.1002/cyto.a.23303 | fresh/frozen PBMC | 20 | 18/20=90% | CXCR3; CCR7 | monocytes, DCs (pDC, cDC), NK, B unions; Treg->Treg; CD4/CD8 naive/memory->Naive/TCM/TEM; Th/Tfh, basophils, granulocytes unmapped | YES |
| OMIP-043 | Carrell 2018, Cytom A 93:190-193, https://doi.org/10.1002/cyto.a.23305 | PBMC, BM, spleen, tonsil | 8 ch | 6/8=75% (routine PE=Ki-67) | Ki-67 (ic); cytoplasmic IgG/IgM/IgA (ic) | n/e | NO (R3) |
| OMIP-044 | Mair 2018, Cytom A 93:402-405, https://doi.org/10.1002/cyto.a.23331 | PBMC + non-lymphoid tissue | 27 | 24/27=88.9% | CD85k (ILT3); CD32; CCR7 | classical mono->CD14 Mono; pDC->pDC; CD141+->cDC1; CD1c+->cDC2; NK, B, T unions; DN DCs unmapped | YES |
| OMIP-046 | Lal 2018, Cytom A 93:499-503, https://doi.org/10.1002/cyto.a.23357 | PBMC | 13 | 11/13=84.6% | Va24 (C15); Vb11 | MAIT->MAIT; CD4+ T, CD8+ T (unions); iNKT unmapped | YES [U] |
| OMIP-047 | Liechti 2018, Cytom A 93:592-596, https://doi.org/10.1002/cyto.a.23488 | human PBMC (B cells) | 16 | 8/16=50% | not itemized | n/e | NO (R3) |
| OMIP-050 | Nettey 2018, Cytom A 93:1094-1096, https://doi.org/10.1002/cyto.a.23608 | human PBMC | 27 | 25/27=92.6% | CXCR3; CCR7 | T-cell subsets, Treg, Tcm, Th1, CD103+ TRM, activated: <3 map (strict) | NO (R5; lenient reading qualifies) |
| OMIP-051 | Liechti 2019, Cytom A 95:150-155, https://doi.org/10.1002/cyto.a.23689 | human PBMC | 27 | 19/27=70.4% | not itemized | n/e | NO (R3) |
| OMIP-053 ATREG | Nowatzky 2019, Cytom A 95:264-267, https://doi.org/10.1002/cyto.a.23704 | PBMC | 11 | 7/11=63.6% | CCR7; FoxP3, Helios, Ki-67 (ic) | n/e | NO (R3) |
| OMIP-053 BTREG | (same paper) | PBMC | 12 | 11/12=91.7% | CCR7 | resting (CD45RA+) Treg->Treg Naive; activated (CD45RA-) Treg->Treg Memory; CD4+ T (Fig. 1A; read as CD4 complement of Treg, union); thymic SE3 unmapped | YES [U][C] |
| OMIP-055 | Bianca Bennstein 2019, Cytom A 95:427-430, https://doi.org/10.1002/cyto.a.23741 | neonatal + adult PB (ILC) | 8 | 6/8=75% (or 5/7) | dump incl. FceRIa; CD94 | n/e | NO (R3) |
| OMIP-056 | Dintwe 2019, Cytom A 95:722-725, https://doi.org/10.1002/cyto.a.23753 | human PBMC | 26 | 13/26=50% | not itemized | n/e | NO (R3) |
| OMIP-058 | Liechti 2019, Cytom A 95:946-951, https://doi.org/10.1002/cyto.a.23850 | PBMC | 27 | 24/27=88.9% (lenient 25/27) | Vd1; CD1d-PBS57 tetramer; CCR7 | gd->gdT; MAIT->MAIT; NK->NK, NK_CD56bright; CD4/CD8 naive/memory->Naive/TCM/TEM; iNKT unmapped | YES |
| OMIP-060 | Liechti 2019, Cytom A 95:1129-1134, https://doi.org/10.1002/cyto.a.23853 | human PBMC, ICS | 27 | 13/27=48.1% | mostly ic (not itemized) | n/e | NO (R3) |
| OMIP-062 | Swieboda 2019, Cytom A 95:1231-1235, https://doi.org/10.1002/cyto.a.23907 | whole blood, cord blood, PBMC, airway aspirates | 13 ch / 16 ab | 12/13=92.3% (15/16 ab) | dump CD14+CD19+FceRIa+CD123 (FceRIa absent) | ILC1/2/3->ILC; MAIT->MAIT; NK, CD4+ T, CD8+ T (unions); neutrophils, eosinophils, NKT-like unmapped | YES [U] |
| OMIP-063 | Payne 2020, Cytom A 97:777-781, https://doi.org/10.1002/cyto.a.24018 | human PBMC | 27 | 21/27=77.8% | CD10, IgG, IgA, CXCR3, CCR7, KLRG1 | n/e | NO (R3) |
| OMIP-064 | Hertoghs 2020, Cytom A 97:1019-1023, https://doi.org/10.1002/cyto.a.24031 | cryopreserved PBMC | 26 | 21/26=80.8% | FceRIg (ic); Ki-67 (ic); CD33; NKG2A; NKG2C | CD14/CD16 Mono; MAIT; gdT; ILC; NK, NK_CD56bright; CD4/CD8 unions | YES |
| OMIP-066 | Ohne 2020, Cytom A 97:1028-1031, https://doi.org/10.1002/cyto.a.24046 | human PB (ILC2) | 13 | <=10/13 (<=76.9%) | KLRG1; NKp44; CD94 | n/e | NO (R3) |
| OMIP-067 | Swanson 2020, Cytom A 97:1032-1036, https://doi.org/10.1002/cyto.a.24189 | human PBMC | 29 ab / 27 ch | 17/29=58.6% (17/27 ch) | not itemized | n/e | NO (R3) |
| OMIP-068 | Cascino 2020, Cytom A 97:1037-1043, https://doi.org/10.1002/cyto.a.24204 | human PBMC | 23 | 18/23=78.3% | HBsAg probe; CD10; CD5; CXCR3; CD32 | n/e | NO (R3) |
| OMIP-069 | Park 2020, Cytom A 97:1044-1051, https://doi.org/10.1002/cyto.a.24213 | PBMC | 39 | 34/39=87.2% | IgG; CCR7; CXCR3; NKG2A; NKG2C | CD14/CD16 Mono; gdT; Treg; CD4/CD8 Naive/TCM/TEM; CD4-CD8- T->dnT; B naive/memory/plasmablast->B naive/B memory/Plasmablast; basophils, NKT-like unmapped | YES (v1 2020; v2 2024 has the identical antigen list, merged) |
| OMIP-070 | Frutoso 2020, Cytom A 97:1052-1056, https://doi.org/10.1002/cyto.a.24230 | human tumour tissue (blood only as matched comparator) | 26 | 23/26=88.5% | NKG2A; Ki-67 (ic); granzyme B (ic) | n/e | NO (R2) |
| OMIP-071 | Wang 2021, Cytom A 99:273-277, https://doi.org/10.1002/cyto.a.24272 | PBMC, whole blood, LN MNC | 28 | 25/28=89.3% | CXCR3; CCR7; CD7 | CD4/CD8 naive/CM/EM->Naive/TCM/TEM; Treg; MAIT; gdT; iNKT, Th/Tfh, TRM unmapped | YES |
| OMIP-074 | Nettey 2021, Cytom A 99:880-883, https://doi.org/10.1002/cyto.a.24341 | human PBMC (IgG/IgA subclasses) | 18 | 6/18=33% | Ig subclasses (not itemized) | n/e | NO (R3) |
| OMIP-075 | Nogimori 2021, Cytom A 99:884-887, https://doi.org/10.1002/cyto.a.24460 | human + macaque PBMC, ICS | 21 | 11/21=52.4% (human config) | mostly ic (not itemized) | n/e | NO (R3) |
| OMIP-077 | Boesch 2022, Cytom A 101:15-20, https://doi.org/10.1002/cyto.a.24481 | RBC-depleted whole-blood leukocytes | 14 | 14/14=100% | none | CD14/CD16 Mono; mDC->cDC1/cDC2; pDC; HSPC; NK; B; T; plasma cells->Plasmablast; granulocytes, NKT, MZB unmapped | YES |
| OMIP-078 | Nogimori 2021, Cytom A 99:893-898, https://doi.org/10.1002/cyto.a.24490 | PBMC | 28 | 27/28=96.4% | IgG | haematopoietic progenitors->HSPC; T, B, NK, DCs, monocytes (unions; abstract only, Fig. 1 subset names not transcribed) | YES [U] |
| OMIP-080 | Vanikova 2022, Cytom A 101:21-26, https://doi.org/10.1002/cyto.a.24510 | human PB after HSCT | 28 | 22/28=78.6% | CD62L; NKG2A; NKG2C; CXCR3; FoxP3 (ic); perforin (ic) | n/e | NO (R3) |
| OMIP-081 | Huys 2022, Cytom A 101:117-121, https://doi.org/10.1002/cyto.a.24511 | human, diagnostic | 21 ab / 10 ch | 15/21=71.4% (5/10 ch) | not itemized | n/e | NO (R3) |
| OMIP-083 | Hally 2022, Cytom A 101:374-379, https://doi.org/10.1002/cyto.a.24545 | human PB monocytes | 18 | 16/18=88.9% | TLR2; slan | classical->CD14 Mono; non-classical->CD16 Mono; intermediate, slan+ unmapped (2) | NO (R5) |
| OMIP-084 | Barros-Martins 2022, Cytom A 101:856-861, https://doi.org/10.1002/cyto.a.24564 | PBMC, CBMC | 27 | 24/27=88.9% | Vd1; NKG2A; Vd3 | gd T->gdT; MAIT->MAIT; CD4+ T, CD8+ T (unions); Vd/Vg subsets unmapped | YES [U] |
| OMIP-087 | Sponaugle 2023, Cytom A 103:184-188, https://doi.org/10.1002/cyto.a.24707 | cryopreserved PBMC (CyTOF) | 32 | 27/32=84.4% | CCR7; CXCR3; FoxP3, Bcl-2, Ki-67 (ic) | CD4 naive/CM/EM->CD4 Naive/TCM/TEM; Treg; gdT; DC, monocyte, B, NK, CD8 unions; TSCM, TTM, TFH unmapped | YES |
| OMIP-090 | Stroukov 2023, Cytom A 103:362-367, https://doi.org/10.1002/cyto.a.24720 | fresh PBMC | 17 | 14/17=82.4% | CCR7; CXCR3; CLA | CD4 conv naive/CM/EM->CD4 Naive/TCM/TEM; Treg (naive/memory)->Treg Naive/Treg Memory | YES |
| OMIP-091 | Anderson 2023, Cytom A 103:543-547, https://doi.org/10.1002/cyto.a.24738 | human PBMC | 26 | 17/26=65.4% | not itemized | n/e | NO (R3) |
| OMIP-094 | Pierzchalski 2023, Cytom A 103:695-702, https://doi.org/10.1002/cyto.a.24766 | whole blood / PBMC | 24 ch / 30 ab | 22/24=91.7% (28/30 ab) | CD62L; CD94 | classical->CD14 Mono; non-classical->CD16 Mono; pDC; MAIT; ILC; mDC->cDC1+cDC2; T, B, NK unions; neutrophils, eosinophils, basophils, NKT, iNKT unmapped | YES |
| OMIP-097 | Spurgeon 2023, Cytom A 103:935-940, https://doi.org/10.1002/cyto.a.24797 | human platelets | - | - | - | platelet subsets (only the Platelet label) | NO (R5) |
| OMIP-098 | Creegan 2023, Cytom A 103:941-946, https://doi.org/10.1002/cyto.a.24802 | human PBMC | 23 | 10/23=43% | not itemized | n/e | NO (R3) |
| OMIP-099 | Zacharias 2024, Cytom A 105:10-15, https://doi.org/10.1002/cyto.a.24799 | PBMC | 30 | 25/30=83.3% | CCR7; FoxP3 (ic); KLRG1; granzyme B (ic); CXCR3 | CD4 CTL; Treg naive/memory->Treg Naive/Memory; CD4/CD8 naive/TCM/TEM; gdT; TFH, TSCM, TEMRA unmapped | YES |
| OMIP-100 | Schofield 2024, Cytom A 105:81-87, https://doi.org/10.1002/cyto.a.24820 | human blood neutrophils | - | - | CD10; CD62L; OLFM4 (ic) | neutrophil subsets (no Hao label) | NO (R5) |
| OMIP-101 | Imbratta 2024, Cytom A 105:165-170, https://doi.org/10.1002/cyto.a.24827 | human PBMC | 27 | 21/27=77.8% | CD33; CD32; CCR7; perforin, GzmB, Ki-67 (ic) | n/e | NO (R3) |
| OMIP-102 50-color | Konecny 2024, Cytom A 105:430-436, https://doi.org/10.1002/cyto.a.24841 | PBMC | 49 | 44/49=89.8% | FceRI; IgG; KLRG1; CXCR3; CCR7 | n/e | NO (R4: 44 matched > 40) |
| OMIP-102 45-color | (same paper) | PBMC | ? | ? | list only in Online Figure 14 (supplement, not read) | ? | UNDETERMINED |
| OMIP-109 | Park 2024, Cytom A 105:807-815, https://doi.org/10.1002/cyto.a.24900 | PBMC | 44 | 39/44=88.6% | IgG; CCR7; GPR56; KLRG1; CXCR3 | B naive/memory; CD14/CD16 Mono; cDC2, pDC; NK, NK_CD56bright; CD4/CD8 Naive/TCM/TEM; Treg; gdT | YES (39 matched, within the 40 cap) |
| OMIP-112 | Waaijer 2025, Cytom A 107:226-232, https://doi.org/10.1002/cyto.a.24927 | peripheral blood leukocytes | 40 ab / 39 ch | 35/39=89.7% (36/40 ab) | CXCR3; CCR7; IgA; IgG | CD14/CD16 Mono; cDC1, cDC2, pDC; NK; ILC; B naive/memory, Plasmablast; CD4/CD8 Naive/TCM/TEM; Treg; MAIT; gdT; granulocytes unmapped | YES |
| OMIP-114 | Thieme-Ehlert 2025, Cytom A 107:364-371, https://doi.org/10.1002/cyto.a.24937 | human PBMC | 35 | 26-27/35 (74-77%) | not itemized | n/e | NO (R3) |
| OMIP-115 | Christensen 2025, Cytom A 107:372-377, https://doi.org/10.1002/cyto.a.24941 | human PB NK cells | 28 ch / 34 ab | 20-21/28 (26-27/34 ab) | not itemized | n/e | NO (R3) |
| OMIP-117 | Venglar 2025, Cytom A 107:641-648, https://doi.org/10.1002/cyto.a.24962 | lymphoid cells + precursors, BM-focused (3 BM + 1 PB) | 40 ab / 36 ch | 32/40=80.0% (29/36 ch=80.6%) | NKG2C; NKG2A; CD33; CD10; CCR7; IgG; BCMA-CAR + CD19-CAR reagents | n/e | NO (R2; flagged) |
| OMIP-118 | Bhattacharya 2025, Cytom A 107:649-657, https://doi.org/10.1002/cyto.a.24966 | human | 37 | <=28/37 (<=75.7%) | not itemized | n/e | NO (R3) |
| OMIP-119 | Harris 2025, Cytom A 107:787-792, https://doi.org/10.1002/cytoa.70001 | human PBMC | 34 | <=26/34 (<=76.5%) | not itemized | n/e | NO (R3) |

#### A2. OMIPs rejected on R2 (species or sample) without further computation
| ID | Citation | Sample (R2 reason) |
|---|---|---|
| OMIP-005 | Foulds 2012, Cytom A 81:360-1, https://doi.org/10.1002/cyto.a.22008 | rhesus macaque |
| OMIP-026 | Neumann 2015, Cytom A 87:800-2, https://doi.org/10.1002/cyto.a.22712 | rhesus macaque |
| OMIP-028 | Pomplun 2015, Cytom A 87:890-3, https://doi.org/10.1002/cyto.a.22727 | rhesus macaque |
| OMIP-031 | Nemoto 2016, Cytom A 89:427-9, https://doi.org/10.1002/cyto.a.22808 | mouse |
| OMIP-032 | Unsworth 2016, Cytom A 89:527-30, https://doi.org/10.1002/cyto.a.22867 | mouse |
| OMIP-035 | Weisgrau 2016, Cytom A 89:799-802, https://doi.org/10.1002/cyto.a.22932 | macaque |
| OMIP-040 | Henry 2017, Cytom A 91:1147-1149, https://doi.org/10.1002/cyto.a.23187 | human prostate tissue |
| OMIP-041 | Toledano Furman 2018, Cytom A 93:182-185, https://doi.org/10.1002/cyto.a.23267 | rat |
| OMIP-045 | Brodie 2018, Cytom A 93:406-410, https://doi.org/10.1002/cyto.a.23336 | human tumours, cell lines |
| OMIP-048 | Jaracz-Ros 2018, Cytom A 93:681-684, https://doi.org/10.1002/cyto.a.23504 | mouse |
| OMIP-049 | Zhu 2018, Cytom A 93:982-986, https://doi.org/10.1002/cyto.a.23598 | human BM (myelopoiesis) |
| OMIP-052 | Donaldson 2019, Cytom A 95:261-263, https://doi.org/10.1002/cyto.a.23670 | macaque |
| OMIP-054 | Dusoswa 2019, Cytom A 95:422-426, https://doi.org/10.1002/cyto.a.23725 | mouse |
| OMIP-057 | Buus 2019, Cytom A 95:726-729, https://doi.org/10.1002/cyto.a.23754 | mouse |
| OMIP-059 | Eich 2019, Cytom A 95:1049-1052, https://doi.org/10.1002/cyto.a.23845 | mouse |
| OMIP-061 | DiPiazza 2019, Cytom A 95:1226-1230, https://doi.org/10.1002/cyto.a.23880 | mouse |
| OMIP-065 | Pantelyushin 2020, Cytom A 97:1024-1027, https://doi.org/10.1002/cyto.a.24168 | dog |
| OMIP-072 | Petersen 2021, Cytom A 99:382-387, https://doi.org/10.1002/cyto.a.24284 | paediatric AML bone marrow |
| OMIP-073 | Bremer 2021, Cytom A 99:875-879, https://doi.org/10.1002/cyto.a.24326 | human thymus |
| OMIP-076 | Mincham 2021, Cytom A 99:888-892, https://doi.org/10.1002/cyto.a.24474 | mouse |
| OMIP-079 | Natalini 2021, Cytom A 99:1171-1175, https://doi.org/10.1002/cyto.a.24509 | mouse |
| OMIP-082 | Doyle 2022, Cytom A 101:196-202, https://doi.org/10.1002/cyto.a.24529 | human intestine |
| OMIP-085 | Roos 2023, Cytom A 103:12-15, https://doi.org/10.1002/cyto.a.24683 | cattle |
| OMIP-086 | Mincham 2023, Cytom A 103:110-116, https://doi.org/10.1002/cyto.a.24702 | mouse |
| OMIP-088 | Birrer 2023, Cytom A 103:189-192, https://doi.org/10.1002/cyto.a.24714 | mouse |
| OMIP-089 | Roos 2023, Cytom A 103:279-282, https://doi.org/10.1002/cyto.a.24718 | cattle |
| OMIP-092 | Bouchard 2023, Cytom A 103:548-550, https://doi.org/10.1002/cyto.a.24739 | rat |
| OMIP-093 | Brandi 2023, Cytom A 103:624-630, https://doi.org/10.1002/cyto.a.24740 | mouse |
| OMIP-095 | Kare 2023, Cytom A 103:839-850, https://doi.org/10.1002/cyto.a.24788 | mouse |
| OMIP-096 | O'Neil 2023, Cytom A 103:851-856, https://doi.org/10.1002/cyto.a.24782 | human tissue TRM |
| OMIP-103 | Hu 2024, Cytom A 105:488-492, https://doi.org/10.1002/cyto.a.24847 | FFPE human intestine (IMC) |
| OMIP-104 | Lambooij 2024, Cytom A 105:493-500, https://doi.org/10.1002/cyto.a.24845 | mouse |
| OMIP-105 | DeNiro 2024, Cytom A 105:659-665, https://doi.org/10.1002/cyto.a.24886 | mouse |
| OMIP-106 | Musil 2024, Cytom A 105:729-736, https://doi.org/10.1002/cyto.a.24892 | AML bone marrow |
| OMIP-107 | Arrigucci 2024, Cytom A 105:737-740, https://doi.org/10.1002/cyto.a.24897 | swine |
| OMIP-108 | Gunes 2024, Cytom A 105:800-806, https://doi.org/10.1002/cyto.a.24899 | pig-to-baboon xenograft |
| OMIP-110 | Jiang 2025, Cytom A 107:9-35, https://doi.org/10.1002/cyto.a.24914 | human intestinal biopsies (also PBMC); TF panel |
| OMIP-111 | Barman 2025, Cytom A 107:221-225, https://doi.org/10.1002/cyto.a.24926 | mouse |
| OMIP-113 | Arrigucci 2025, Cytom A 107:289-292, https://doi.org/10.1002/cyto.a.24935 | swine |
| OMIP-116 | Balin 2025, Cytom A 107:501-507, https://doi.org/10.1002/cyto.a.24951 | human thymus |
| OMIP-120 | Foderaro 2026, Cytom A 109:317-349, https://doi.org/10.1002/cyto.a.70034 | mouse |
| OMIP-121 | Luong 2026, Cytom A 109:393-412, https://doi.org/10.1002/cyto.a.70040 | dog |

#### A3. Standard panels (HIPC, the ONE Study, EuroFlow peripheral-blood tubes)
| ID | Citation | Sample | Countable | Matched | Unmatched | Populations -> Hao | Qualifies |
|---|---|---|---|---|---|---|---|
| HIPC Treg tube | Maecker 2012, Nat Rev Immunol 12:191-200, https://doi.org/10.1038/nri3158 | PBMC | - | - | - | - | NO (R6: already audited) |
| HIPC B cell tube | same | PBMC | - | - | - | - | NO (R6) |
| HIPC DC/mono/NK tube | same | PBMC | - | - | - | - | NO (R6) |
| HIPC T cell tube | Maecker 2012 (above); Finak 2016, Sci Rep 6:20686, https://doi.org/10.1038/srep20686 | PBMC | 7 | 6/7=85.7% | CCR7 | CD4/CD8 naive, CM, EM -> Naive, TCM, TEM | YES |
| HIPC Th1/2/17 tube | same | PBMC | 7 | 6/7=85.7% | CXCR3 | Th1/Th2/Th17 and activated unmapped; CD4 T, CD8 T unions (2) | NO (R5) |
| ONE Study ONE 01 | Streitz 2013, Transplant Res 2:17, https://doi.org/10.1186/2047-1440-2-17 | lysed EDTA whole blood | 9 | 9/9 | none | CD14 Mono, CD16 Mono, NK, NK_CD56bright (+T/B unions) | YES [P] |
| ONE Study ONE 02 | same | lysed whole blood | 6 seen | 6/6 | none | gdT; ab CD4, ab CD8 unions | YES [U][P] |
| ONE Study ONE 03 | same | lysed whole blood | 9 | 9/9 | none | CD57+, HLA-DR+, CD27-/CD28- activation subsets unmapped; CD4, CD8 unions (2) | NO (R5) |
| ONE Study ONE 04 | same | lysed whole blood | 9 | 7/9=77.8% | CCR7; CD62L | n/e | NO (R3) |
| ONE Study ONE 05 | same | lysed whole blood | 8 | 8/8 | none | Plasmablast; switched memory -> B memory; non-switched -> B intermediate (flag) | YES [P] |
| ONE Study ONE 06 | same | lysed whole blood | 8 ch / 12 ab | 8/8 (12/12 ab) | none | pDC; BDCA3+ mDC -> cDC1; BDCA3- mDC -> cDC2 | YES [P] |
| EuroFlow LST | van Dongen 2012, Leukemia 26:1908-75, https://doi.org/10.1038/leu.2012.120 | PB (screening) | 8 ch / 12 ab | 5/8=62.5% (9/12 ab) | CD8+lambda; CD56+kappa; CD5 | n/e | NO (R3) |
| EuroFlow SST | same | CSF, vitreous | 8 | 6/8=75% | CD8+lambda; CD56+kappa | n/e | NO (R2, R3) |
| EuroFlow PIDOT | van Dongen 2019, Front Immunol 10:1271, https://doi.org/10.3389/fimmu.2019.01271 | EDTA PB | 8 ch / 12 ab | 8/8 (12/12 ab) | none | 27 named populations; see B | YES |
| EuroFlow SCID-RTE tube | same; also Kalina 2020, Front Immunol 11:371, https://doi.org/10.3389/fimmu.2020.00371 | PB | 8 | 7/8=87.5% | CD62L | CD4/CD8 Naive, TCM, TEM; gdT | YES |
| EuroFlow T-cell subset tube | van Dongen 2019 | PB | 8 | 7/8=87.5% | CCR7 | CD4/CD8 Naive, TCM, TEM; gdT | YES |
| EuroFlow Pre-GC B-cell tube | same | PB | 8 | 7/8=87.5% | CD5 | B naive, B memory, B intermediate, Plasmablast | YES |
| EuroFlow Post-GC B-cell tube | same | PB | 8 | 6/8=75% | IgE+IgA; IgG+IgA | n/e | NO (R3) |
| EuroFlow IgH-isotype tube I | same | PB | 8 | 6/8=75% | IgG4+IgG2; IgG1+IgG2 | n/e | NO (R3) |
| EuroFlow IgH-isotype tube II | same | PB | 8 | 6/8=75% | IgG3+IgA1; IgA2+IgA1 | n/e | NO (R3) |
| EuroFlow BM-BCP tube | same | bone marrow | 10 | 6/10 | cyTdT, cyCD79a, cyIgM (ic); CD10 | n/e | NO (R2, R3) |
| EuroFlow TCD4 IMM V3 | Botafogo 2020, Front Immunol 11:166, https://doi.org/10.3389/fimmu.2020.00166 | PB | 14 | 11/14=78.6% | cyCD154 (ic); CD62L; CXCR3 | n/e | NO (R3) |
| EuroFlow innate myeloid (IMC) V4 | van der Pan 2022, Front Immunol 13:935879, https://doi.org/10.3389/fimmu.2022.935879 | PB | 14 | 9/14=64.3% | CD5; CD62L; slan+FceRI; CD33; CD300e+CD303 | n/e | NO (R3) |
| EuroFlow BIgH-IMM | Delgado 2023, Front Immunol 14:1268686, https://doi.org/10.3389/fimmu.2023.1268686 | PB | 14 ch / 18 ab | <=11/18 ab (~71-79% by channel) | IgG1-4, IgA1-2, CD5 | n/e | NO (R3) |
| EuroFlow NKp80 study | Moran-Plata 2024, Front Immunol 15:1423689, https://doi.org/10.3389/fimmu.2024.1423689 | PB | - | - | NKp80 absent from Hao | - | NO (R1: marker-selection study, no defined tube) |

Notes on the standard panels:
- **ONE Study.** The full panel matrices are in Streitz 2013, Additional file 1 (Figure S1), which I did not read. I
  rebuilt each list from that paper's Figure 2–7 gating captions; CD45 is gated in every panel. The caption markers
  together give exactly 30 epitopes, matching the "30 different epitopes divided into 6 different panels" in Kverneland
  2016 (Cytometry A 89:543, https://doi.org/10.1002/cyto.a.22855). Among those 30, only CCR7 and CD62L are absent from
  Hao.
- **EuroFlow 12-colour tube.** The combined PIDOT+SCID-RTE 12-colour tube (Kalina 2020) scores 11/12, but I merged it
  rather than listing it; see C10.

### (B) Qualifying panels in draw order

0-based index; matched channels as Hao antibody names; a "+" joins antibodies sharing one channel; "/" lists the
alternative Hao clones or names for one antigen.

0. **OMIP-003** (9/11 = 81.8%). Matched: IgD, CD24, CD21, CD38-1/CD38-2, CD45-1/CD45-2, CD3-1/CD3-2, CD27, CD95, CD19.
   Populations: naive B -> B naive; memory B -> B memory; plasmablasts -> Plasmablast.
1. **OMIP-004** (12/14 = 85.7%). Matched: CD45-1/CD45-2, CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, CD25, CD27, CD38-1/CD38-2,
   CD39, CD45RA, CD103, CD127, HLA-DR. Populations: Treg -> Treg; naive CD4+ -> CD4 Naive; naive CD8+ -> CD8 Naive.
2. **OMIP-013** (11/12 = 91.7%). Matched: CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, CD27, CD28, CD31, CD45RA, CD57, CD95,
   CD127, CD244. Populations: CD4 and CD8 TNV -> CD4/CD8 Naive; TCM -> CD4/CD8 TCM; TTM, TEM -> CD4/CD8 TEM (TSCM, TTE,
   RTE unmapped).
3. **OMIP-015** (12/12 = 100.0%). Matched: CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, CD25, CD127, CD39, CD73, CD38-1/CD38-2,
   CD45RA, CD45RO, HLA-DR, CD279. Populations: Treg -> Treg; CD4+ T (complement of Treg) -> CD4
   Naive+TCM+TEM+CTL+Proliferating; CD8+ T -> CD8 labels [U][C].
4. **OMIP-018** (12/14 = 85.7%). Matched: CD3-1/CD3-2, CD4-1/CD4-2, CD45RA, CD95, CD194, CD196, CD185, CD195, CD193,
   CCR10, CD294, CD14+CD16+CD19. Populations: CD4 naive -> CD4 Naive; TCM -> CD4 TCM; TEM -> CD4 TEM (TSCM, Th subsets
   unmapped).
5. **OMIP-020** (9/10 = 90.0%). Matched: CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, CD16, CD27, CD28, CD45RA, TCR-2, TCR-V-2.
   Populations: gd T (Vd1+, Vd2+, DN) -> gdT; CD4+ T, CD8+ T -> CD4/CD8 label unions [U].
6. **OMIP-023** (10/10 = 100.0%). Matched: CD45-1/CD45-2, CD3-1/CD3-2, CD8/CD8a+CD19+CD14, CD4-1/CD4-2, CD25, CD127,
   CD38-1/CD38-2, HLA-DR, CD16+CD56-1/CD56-2, CD69. Populations: classical mono -> CD14 Mono; non-classical -> CD16
   Mono; Treg -> Treg; T, B, NK unions (intermediate mono, granulocytes, NKT unmapped).
7. **OMIP-024** (15/17 = 88.2%). Matched: CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, CD19, CD14, CD56-1/CD56-2, CD16, TCR-2,
   TCR-V-2, CD25, CD127, CD45RA, CD57, HLA-DR, CD38-1/CD38-2. Populations: classical -> CD14 Mono; non-classical -> CD16
   Mono; gd T (Vd2+/-) -> gdT; Treg -> Treg; CD4/CD8 unions.
8. **OMIP-029** (10/12 = 83.3%). Matched: CD2, CD16, CD56-1/CD56-2, CD3-1/CD3-2, CD4-1/CD4-2, CD158, CD158b, CD314,
   CD335, CD337. Populations: NK cells -> NK+NK_CD56bright+NK Proliferating; CD4+ T, CD8+ T -> CD4/CD8 unions [U].
9. **OMIP-030** (13/16 = 81.2%). Matched: CD20, CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, CD45RA, CD25, CD127, CCR10, CD185,
   CD194, CD196, CD161, CD38-1/CD38-2. Populations: Treg -> Treg; mNKT/MAIT surrogate -> MAIT (flag); CD4+, CD8+ T ->
   unions (Th subsets unmapped) [U].
10. **OMIP-033** (12/13 = 92.3%). Matched: CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, CD45RA, CD27, CD28, CD194, CD196, CD294,
    CD19, IgD, CD138-1/CD138-2. Populations: CD4/CD8 naive, CM, EM -> CD4/CD8 Naive, TCM, TEM; naive/memory B -> B
    naive/B memory; plasma cells -> Plasmablast (Th subsets unmapped).
11. **OMIP-034** (26/27 = 96.3%). Matched: CD45-1/CD45-2, CD19, CD4-1/CD4-2, CD45RO, CD20, CD56-1/CD56-2, CD25, CD169,
    CD123, CD45RA, CD303, Siglec-8, CD1c, CD11c, CD69, IgD, CD127, CD36, CD27, CD8/CD8a, CD16, CD3-1/CD3-2, CD14,
    CD38-1/CD38-2, HLA-DR, CD15. Populations: CD27-IgD+ B -> B naive; CD27+/- memory B -> B memory (CD27+IgD+ -> B
    intermediate, flag); plasmablasts -> Plasmablast; CD56+CD16+ NK -> NK; CD56++ NK -> NK_CD56bright; CD14++ -> CD14
    Mono; CD16+ -> CD16 Mono; pDC -> pDC; CD1c+ mDC -> cDC2 (granulocytes unmapped).
12. **OMIP-037** (13/16 = 81.2%). Matched: TCR-2, CD127, CD8/CD8a, CD279, CD3-1/CD3-2, CD16, CD137, CD56-1/CD56-2,
    CD223, TIGIT, CD366, CD4-1/CD4-2, CD14+CD19. Populations: gd T -> gdT; Treg (Fig. 1E) -> Treg; NK, CD4+ T, CD8+ T ->
    unions (iNKT unmapped) [U].
13. **OMIP-042** (18/20 = 90.0%). Matched: CD14, CD16, HLA-DR, CD56-1/CD56-2, CD38-1/CD38-2, CD20, CD4-1/CD4-2, CD194,
    CD8/CD8a, CD25, CD196, CD3-1/CD3-2, CD45RA, CD11c, CD185, CCR10, CD123, CD127. Populations: CD4/CD8 Tnaive, Tcm, Tem
    -> Naive, TCM, TEM; Treg -> Treg; pDC -> pDC; classical/non-classical mono -> CD14/CD16 Mono; NK subsets ->
    NK/NK_CD56bright (Th, Tfh, basophils, granulocytes unmapped).
14. **OMIP-044** (24/27 = 88.9%). Matched: CD40, CD16, CD56-1/CD56-2, CD3-1/CD3-2, CD86, CD45-1/CD45-2, CX3CR1, CD45RA,
    CD141, CD172a, CD14, CD11b-1/CD11b-2, CD123, CD26-1/CD26-2, CD272, CD8/CD8a, CD38-1/CD38-2, CD163, CD80, CD19,
    CD4-1/CD4-2, CD1c, CD11c, HLA-DR. Populations: classical mono -> CD14 Mono; pDC -> pDC; CD141+ DC -> cDC1; CD1c+ DC
    -> cDC2; NK, B, T (CCR7/CD45RA) unions (DN DCs unmapped).
15. **OMIP-046** (11/13 = 84.6%). Matched: CD14+CD19, CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, CD161, TCR-V-7.2,
    CD38-1/CD38-2, CD57, HLA-DR, CD279, TIGIT. Populations: MAIT -> MAIT; CD4+ T, CD8+ T -> unions (iNKT unmapped) [U].
16. **OMIP-053 BTREG** (11/12 = 91.7%). Matched: CD8/CD8a, CD3-1/CD3-2, CD4-1/CD4-2, CD127, CD25, CD45RA, HLA-DR,
    CD38-1/CD38-2, CD39, CD226, TIGIT. Populations: resting CD45RA+ Treg -> Treg Naive (l3); activated CD45RA- Treg ->
    Treg Memory (l3); CD4+ T (complement of Treg) -> CD4 conventional labels (thymic SE3 unmapped) [U][C].
17. **OMIP-058** (24/27 = 88.9%). Matched: CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, TCR-V-9, TCR-V-2, CD161, TCR-V-7.2, CD16,
    CD56-1/CD56-2, CD27, CD28, CD45RA, CD95, CD122, CD127, CD195, CD185, HLA-DR, CD38-1/CD38-2, CD57, CD279, CD244,
    CD158b, CD314. Populations: gd T -> gdT; MAIT -> MAIT; CD56dim NK -> NK; CD56bright -> NK_CD56bright; CD4/CD8
    naive/memory -> Naive/TCM/TEM (Vd/Vg subsets, iNKT unmapped).
18. **OMIP-062** (12/13 = 92.3%). Matched: CD127, CD4-1/CD4-2, CD16, CD8/CD8a, TCR-V-7.2, CD45-1/CD45-2, CD117,
    CD3-1/CD3-2, CD161, CD56-1/CD56-2, CD294, CD66b. Populations: ILC1/2/3 -> ILC; MAIT -> MAIT; NK, CD4+ T, CD8+ T ->
    unions (neutrophils, eosinophils, NKT-like unmapped) [U].
19. **OMIP-064** (21/26 = 80.8%). Matched: CD16, CD3-1/CD3-2, CD19, HLA-DR, CD27, CD8/CD8a, TCR-2, CD314, CD56-1/CD56-2,
    TCR-V-2, CD38-1/CD38-2, CD57, CD4-1/CD4-2, TCR-V-7.2, CD14, CD127, CD335, CD294, CD117, CD337, CD161. Populations:
    classical -> CD14 Mono; non-classical -> CD16 Mono; MAIT; gd T -> gdT; ILC subsets -> ILC; NK -> NK, NK_CD56bright;
    CD4/CD8 unions.
20. **OMIP-069** (34/39 = 87.2%). Matched: CD45-1/CD45-2, CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, CD25, TCR-2, CD14, CD16,
    CD11c, CD19, CD20, CD24, CD39, IgD, IgM, CD141, CD1c, CD123, CD2, CD56-1/CD56-2, CD27, CD28, CD45RA, CD95, CD127,
    CD337, CD196, CD195, CD185, HLA-DR, CD38-1/CD38-2, CD57, CD279, CD314. Populations: classical/non-classical mono ->
    CD14/CD16 Mono; gd T -> gdT; Treg -> Treg; CD4/CD8 naive/memory -> Naive/TCM/TEM; CD4-CD8- T -> dnT; IgD+CD27- B ->
    B naive; memory B -> B memory; plasmablasts -> Plasmablast; NK; DCs (basophils, NKT-like unmapped).
21. **OMIP-071** (25/28 = 89.3%). Matched: CD45-1/CD45-2, CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, CD56-1/CD56-2, CD25,
    CD127, TCR-V-7.2, TCR-2, TCR-V-24-J-18, CD184, CD185, CD186, CD194, CD196, CD314, CD69, CD103, CD45RO, CD161, CD28,
    CD95, CD57, CD279, HLA-DR. Populations: CD4/CD8 naive, CM, EM -> Naive, TCM, TEM; Treg -> Treg; MAIT -> MAIT; gd T
    -> gdT (iNKT, Th/Tfh, TRM unmapped).
22. **OMIP-077** (14/14 = 100.0%). Matched: CD1c, CD3-1/CD3-2, CD14, CD15, CD16, CD19, CD34, CD38-1/CD38-2,
    CD45-1/CD45-2, CD56-1/CD56-2, CD123, CD141, CD193, HLA-DR. Populations: classical/non-classical mono -> CD14/CD16
    Mono; mDC -> cDC1/cDC2; pDC -> pDC; CD34+ -> HSPC; NK; B; T; plasma cells -> Plasmablast (granulocytes, NKT, MZB
    unmapped).
23. **OMIP-078** (27/28 = 96.4%). Matched: CD57, CD127, CD38-1/CD38-2, CD34, CD1c, IgM, CD133-1/CD133-2, CD11c,
    CD56-1/CD56-2, CD4-1/CD4-2, CD27, IgD, CD3-1/CD3-2, CD303, CD123, CD45RO, CD138-1/CD138-2, CD16, CD19, CD24, CD279,
    CD11b-1/CD11b-2, CD45-1/CD45-2, CD8/CD8a, CD141, HLA-DR, CD14. Populations: haematopoietic progenitors -> HSPC; T,
    B, NK, DCs, monocytes -> unions (abstract; Fig. 1 subset names not transcribed) [U].
24. **OMIP-084** (24/27 = 88.9%). Matched: CD195, CD16, CD56-1/CD56-2, TCR-V-7.2, CD3-1/CD3-2, CD69, CD8/CD8a, CD186,
    CD57, CX3CR1, CD4-1/CD4-2, CD45RA, CD127, CD279, CD196, TCR-V-9, TCR-V-2, TCR-2, CD25, CD314, CD28, CD27, CD161,
    CD38-1/CD38-2. Populations: gd T -> gdT; MAIT -> MAIT; CD4+ T, CD8+ T -> unions (Vd/Vg subsets unmapped) [U].
25. **OMIP-087** (27/32 = 84.4%). Matched: CD45-1/CD45-2, CD56-1/CD56-2, CD16, CD11c, CD14, CD19, CD3-1/CD3-2, TCR-2,
    CD4-1/CD4-2, CD8/CD8a, CD45RA, CD28, CD27, CD95, CD99, CD127, CD196, CD194, CD185, CD195, CCR10, CD279, CD57, CD25,
    HLA-DR, CD38-1/CD38-2, CD31. Populations: CD4 naive, CM, EM -> CD4 Naive, TCM, TEM; Treg -> Treg; TCRgd -> gdT; DCs,
    monocytes, B, NK, CD8 unions (TSCM, TTM, TE, Tfh, Th unmapped).
26. **OMIP-090** (14/17 = 82.4%). Matched: CD3-1/CD3-2, CD4-1/CD4-2, CD25, CD127, CD45RA, CD28, CD95, CD193, CD194,
    CD195, CD196, CCR10, CD185, Integrin-7. Populations: conventional CD4 naive/CM/EM -> CD4 Naive/TCM/TEM; naive/memory
    Treg -> Treg Naive/Treg Memory (homing subsets unmapped).
27. **OMIP-094** (22/24 = 91.7%). Matched: CD45-1/CD45-2, CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a+CD14+CD177+CD19, CD25,
    TCR-2+CD24+CD123, TCR-V-2, TCR-V-7.2, CD161, TCR-V-24-J-18, CD16, CD39, IgD+CD57, CD11c, CD56-1/CD56-2, CD45RA,
    CD27, CD127, HLA-DR, CD38-1/CD38-2, CD279, CD69. Populations: classical -> CD14 Mono; non-classical -> CD16 Mono;
    pDC -> pDC; MAIT -> MAIT; ILC -> ILC; mDC -> cDC1+cDC2; T, B, NK unions (neutrophils, eosinophils, basophils, NKT,
    iNKT unmapped).
28. **OMIP-099** (25/30 = 83.3%). Matched: CD45-1/CD45-2, CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, TCR-2, CD127, CD25, CD27,
    CD28, CD45RA, CD45RO, CD73, CD95, CD38-1/CD38-2, CD39, CD56-1/CD56-2, HLA-DR, CD49d, CD11a/CD18, CD226, CD194,
    CD196, CD185, CD279, CD366. Populations: GzmB+ CD4 -> CD4 CTL; naive/memory Treg -> Treg Naive/Memory; CD4/CD8
    naive, TCM, TEM -> Naive, TCM, TEM; gd T -> gdT (Tfh, TSCM, TEMRA, Th unmapped).
29. **OMIP-109** (39/44 = 88.6%). Matched: CD45-1/CD45-2, CD19, CD20, CD24, IgD, IgM, CD14, CD11b-1/CD11b-2, CD16, CD1c,
    CD11c, CD123, CD2, CD56-1/CD56-2, CD314, CD337, CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, CD25, CD127, TCR-2, CD27, CD28,
    CD45RA, CD95, CD103, CD161, CD226, CD38-1/CD38-2, CD39, CD185, CD195, CD196, HLA-DR, CD57, CD279, TIGIT, CD366.
    Populations: IgD+CD27- -> B naive; IgD- memory -> B memory; plasmablasts -> Plasmablast; classical/non-classical
    mono -> CD14/CD16 Mono; cDC2, pDC; NK, NK_CD56bright; CD4/CD8 Naive/TCM/TEM; Treg; gdT.
30. **OMIP-112** (35/39 = 89.7%). Matched: Integrin-7, CD103, CD11b-1/CD11b-2, CD11c, CD123, CD127, CD14, CD141, CD16,
    CD161, CD185, CD19, CD194, CD196, CD1c, CD24, CD25, CD27, CD278, CD279, CD28, CD294, CD3-1/CD3-2, CD38-1/CD38-2,
    CD4-1/CD4-2, CD45-1/CD45-2, CD45RA, CD56-1/CD56-2, CD8/CD8a, CD69, HLA-DR, IgD+TCR-V-7.2, IgM, TCR-2, TIGIT.
    Populations: classical/non-classical -> CD14/CD16 Mono; cDC1, cDC2, pDC; NKdim -> NK; NKbright -> NK_CD56bright;
    ILC; IgD+CD27- -> B naive; memory -> B memory; plasmablasts -> Plasmablast; Treg; MAIT; gdT; CD4/CD8 subsets
    (granulocytes, basophils unmapped).
31. **EuroFlow PIDOT** (8/8 = 100.0%). Matched: CD27, CD45RA, CD8/CD8a+IgD, CD16+CD56-1/CD56-2, CD4-1/CD4-2+IgM,
    CD19+TCR-2, CD3-1/CD3-2, CD45-1/CD45-2. Populations: pre-GC naive B -> B naive; switched memory -> B memory;
    unswitched memory -> B intermediate (flag); plasmablasts -> Plasmablast; TCRgd -> gdT; CD4/CD8 naive -> Naive; CM/TM
    -> TCM; EM -> TEM; NK; classical/non-classical mono -> CD14/CD16 Mono; DCs (basophils, neutrophils, eosinophils, TD
    unmapped).
32. **EuroFlow Pre-GC B-cell tube** (7/8 = 87.5%). Matched: CD27, IgM, CD38-1/CD38-2, IgD, CD19, CD21, CD24.
    Populations: CD5+/CD5- naive B -> B naive; unswitched memory -> B intermediate (flag); switched memory -> B memory;
    plasmablasts -> Plasmablast (immature/transitional unmapped).
33. **EuroFlow SCID-RTE tube** (7/8 = 87.5%). Matched: CD4-1/CD4-2, CD45RO, CD31, HLA-DR, TCR-2, CD3-1/CD3-2, CD8/CD8a.
    Populations: CD4/CD8 naive -> Naive; CM/TM -> TCM; EM -> TEM; TCRgd -> gdT (RTE, TD, HLA-DR+ unmapped).
34. **EuroFlow T-cell subset tube** (7/8 = 87.5%). Matched: CD27, CD4-1/CD4-2, CD45RO, CD28, TCR-2, CD3-1/CD3-2,
    CD8/CD8a. Populations: CD4/CD8 naive -> Naive; CM -> TCM; TM, EM -> TEM; TCRgd -> gdT (TE, TD unmapped).
35. **HIPC T cell tube** (6/7 = 85.7%). Matched: CD3-1/CD3-2, CD4-1/CD4-2, CD8/CD8a, CD45RA, CD38-1/CD38-2, HLA-DR.
    Populations: CD4/CD8 naive -> Naive; central memory -> TCM; effector memory -> TEM (effector/TEMRA, activated
    unmapped).
36. **ONE Study ONE 01** (9/9 = 100.0%). Matched: CD45-1/CD45-2, CD14, CD64, CD16, CD56-1/CD56-2, CD3-1/CD3-2,
    CD4-1/CD4-2, CD8/CD8a, CD19. Populations: classical -> CD14 Mono; non-classical -> CD16 Mono; CD56dim NK -> NK;
    CD56bright -> NK_CD56bright; T, CD4, CD8, B unions (intermediate, CD16+CD64+ mono unmapped) [P].
37. **ONE Study ONE 02** (6/6 = 100.0%). Matched: CD45-1/CD45-2, CD3-1/CD3-2, TCR-1, TCR-2, CD4-1/CD4-2, CD8/CD8a.
    Populations: gd T -> gdT; ab CD4+ -> CD4 union; ab CD8+ -> CD8 union [U][P].
38. **ONE Study ONE 05** (8/8 = 100.0%). Matched: CD45-1/CD45-2, CD19, CD21, CD38-1/CD38-2, IgD, IgM, CD27, CD24.
    Populations: plasmablasts -> Plasmablast; class-switched memory -> B memory; non-switched memory -> B intermediate
    (flag) (transitional, CD21low unmapped) [P].
39. **ONE Study ONE 06** (8/8 = 100.0%). Matched: CD45-1/CD45-2, CD3-1/CD3-2+CD14+CD19+CD20+CD56-1/CD56-2, HLA-DR,
    CD11c, CD16, CD141, CD123, CD303. Populations: pDC -> pDC; BDCA3+ mDC -> cDC1; BDCA3-CD16- mDC -> cDC2 (flag); CD16+
    mDC unmapped [P].

### (C) Ambiguous decisions: my decision, the reason, and the effect on n (primary n = 40)

#### C1. Lineage totals as unions in R5 [U]
- **Decision.** A named lineage population counts as one mapped population, through the union of its Hao labels.
  Examples: CD4+ T, CD8+ T, NK cells, B cells, monocytes, DCs. Following the same precedent:
  - A gating parent does not count on top of its own named children. For example, a CD3+ gate does not count alongside
    CD4+ and CD8+.
  - Unnamed remainders do not count.
- **Reason.** This is the HIPC-audit precedent (`hipc_audit.py` `labels()`: cDC = cDC1+cDC2, CD4 memory = TCM+TEM+CTL,
  "Lineage+ (T/B)").
- **Who depends on it (11).** 015, 020, 029, 030, 037, 046, 053 BTREG, 062, 078, 084, ONE 02.
- **Effect.** If only single Hao l2/l3 labels count, n = 29.

#### C2. "CD4+ T" read as the complement of Treg [C]
- **Decision.** 015 and 053 BTREG name CD4+ T cells and also Treg inside them. I read CD4+ T as the conventional CD4
  complement, as the HIPC Treg-tube audit did: it used "CD4 naive" and "CD4 memory" alongside "Treg naive" and "Treg
  memory".
- **Effect if rejected.** Under a strict reading where classes must not overlap, both fall to 2 populations: −2, so n =
  38.
- **Not extended to DN T.** I did not apply the complement step to a CD3+ gate minus CD4 and CD8, because that leaves an
  unnamed double-negative remainder. Applying it there would admit ONE 03 and the HIPC Th1/2/17 tube: +2.

#### C3. R2 and panels built for several sample types
- **Decision.** Blood must be a design target of the panel.
- **Admitted** as multi-sample panels that include blood:
  - 003 (PBMC, BM, tonsil)
  - 033 (fresh CSF + fresh whole blood)
  - 044 (PBMC + tissue)
  - 062 (whole blood, cord blood, PBMC, airway aspirates)
  - 071 (PBMC, whole blood, lymph-node MNC)
  - 084 (PBMC, CBMC)
- **Effect of a blood-only reading.** −6, so n = 34.
- **Rejected** because blood was only a comparator or secondary sample:
  - 070: tumour NK panel. R3 would be 23/26 = 88.5%; R5 was not evaluated.
  - 117: BM-focused; validated on 3 BM + 1 PB. R3 would be 32/40 = 80.0% by antibody and 29/36 = 80.6% by channel,
    counting its BCMA-CAR and CD19-CAR reagents as unmatched; R5 was not evaluated.
  - 110: intestinal transcription-factor panel; not computed.
- **Effect of a looser reading.** Up to +2 (070, 117), if they pass R5.

#### C4. Tetramers and probes (strict reading)
- **Decision.** pMHC multimers, CD1d tetramers, the HBsAg probe and CAR reagents are unmatched.
- **Lenient alternative.** The CD1d tetramer (iNKT) would match TCR-V-24-J-18 (clone 6B11).
- **Effect.**
  - 021 becomes 11/13 = 84.6% and passes R5 (gdT, MAIT, CD4/CD8 Naive/TCM/TEM): +1, inserted at index 6.
  - 019 also reaches 84.6% but still fails R5. HSC maps to HSPC, and the classical-T populations are a union; Vγ9/Vδ
    subsets and iNKT are unmapped.
  - 037 and 058 already qualify.

#### C5. Intracellular markers; CTLA-4 in OMIP-036
- **Decision.** Intracellular markers never match. 036's Online Table 2 (supplement, not read) shows a Cytofix/Cytoperm
  step, so I read CTLA-4 as intracellular: 11/15 = 73.3%, a fail.
- **Effect if surface-stained.** 12/15 = 80.0%, passing R3, with R5 not evaluated: potential +1 at index 12.
- **CD107a.** Counted as a surface match.

#### C6. OMIP-043's open PE channel
- **Decision.** As routinely configured, PE carries Ki-67 (intracellular) and FITC carries cytoplasmic IgG/IgM/IgA
  (intracellular). That gives 6/8 = 75%, a fail on R3. The CD3+CD14+CD15+CD193 dump matches.
- **Effect.** With CD138 or HLA-DR in PE (both offered as alternatives) it is 7/8 = 87.5%. R5 would then pass (ASC ->
  Plasmablast, memory B -> B memory, naive B -> B naive): +1 at index 14.
- **Correction.** This corrects an earlier note of mine that R5 would fail anyway.

#### C7. OMIP-050 and R5
- **Decision.** It names T cells, Treg, activated T cells and CD103+ tissue-resident T cells. CD4 and CD8 appear only as
  lineage markers in its reagent table, not as named populations. So 2 populations map, and it fails R5.
- **Effect.** If CD4 T and CD8 T are inferred from the lineage markers: +1 at index 16.

#### C8. The ONE Study rows [P]
- **Decision.** I rebuilt the marker lists from the gating captions (see the A3 note).
- **ONE 02** shows 6 of up to 9 colours. It would fail R3 only if its unseen markers included both CCR7 and CD62L.
- **The others** are at or near the colour maximum.
- **Effect.** Without these rows, n = 36. The other readings to settle before the draw are listed under "Before the
  draw" at the end.

#### C9. OMIP-102 45-colour version
- **Status.** Undetermined. Its marker list exists only in Online Figure 14 (supplement, not read).
- **Arithmetic.** The 50-colour panel has 44 matched markers out of 49 countable, and 5 unmatched (FcεRI, IgG, KLRG1,
  CXCR3, CCR7). The 45-colour version would pass R4 only if at least 4 of the 5 markers it drops are Hao-matched.
- **Effect.** If it qualifies: +1 at index 29.

#### C10. Variants of the same panel
- **Merged.**
  - OMIP-069 v2 (Park 2024, Cytom A 105:791, https://doi.org/10.1002/cyto.a.24898) has the same antigen list as v1 and
    is merged into 069.
  - The EuroFlow combined PIDOT+SCID-RTE 12-colour tube (Kalina 2020) scores 11/12 but is merged. It is a footnote
    option with no channel layout, and its antigens are the union of two tubes already listed, so a separate row would
    count them twice in the draw.
- **Separate rows.** OMIP-053 ATREG and BTREG; OMIP-102 50-colour and 45-colour.

#### C11. Stacked channels
- **Decision.** I computed every stacked panel both by channel and by antibody, and no verdict changes. Checked: 023,
  062, 094, 112, PIDOT, ONE 06, 117, 055, 043, 067, 081, 115, LST, Post-GC.
- **Specific cases.**
  - 112: APC carries both IgD and Vα7.2; both match.
  - 087: CD45 appears twice and is counted once.
  - 018 and 030: CCR6 (018) and CXCR5 (030) are biotin + streptavidin, each counted as one marker.
  - Not counted: 053 BTREG's "open" channel (no assigned marker) and the Fc block in 037.

#### C12. Antigen identities (the match holds; the Hao name is flagged)
- TCRαβ -> TCR-1 and TCRγδ -> TCR-2 is my tentative reading of Hao's names. Both antibodies exist, so no verdict depends
  on which is which.
- 003 "CD45/B220" (RA3-6B2) -> CD45. B220 is a CD45 isoform; CD45RA would also match.
- CD11a -> CD11a/CD18.
- β7 -> Integrin-7.
- KIR2DL1 (HP-MA4) -> CD158; DX27 -> CD158b.
- 6B11 -> TCR-V-24-J-18.
- 071's "TCR γ7.2" is read as Vα7.2 (OF-5A12) -> TCR-V-7.2.
- Vδ2 -> TCR-V-2; Vγ9 -> TCR-V-9.

#### C13. Unswitched (IgD+/IgM+ CD27+) memory B -> B intermediate
- **Decision.** The HIPC B-tube audit used Hao's B naive, B intermediate, B memory and Plasmablast as its classes, which
  implicitly pairs unswitched memory with B intermediate. I followed that pairing.
- **Effect.** Only ONE 05 depends on it. If it is mapped to B memory instead, ONE 05 has 2 populations: −1.

#### C14. Approximate population mappings (flagged, no verdict depends on them alone)
- 030: CD161-based mNKT/MAIT surrogate -> MAIT.
- 053 BTREG: surface-equivalent resting/activated Treg -> Treg Naive/Memory (l3).
- ONE 06: BDCA3− CD16− mDC -> cDC2.
- PIDOT: pre-GC B (immature + naive) -> B naive.
- 034: CD27+IgD+ -> B intermediate.

#### C15. OMIP-078 populations come from its abstract
- The abstract names T, B, NK, DCs, monocytes and haematopoietic progenitors (-> HSPC).
- The Figure 1 subset names are inside the image and were not transcribed.
- It passes R5 through [U].

#### C16. The EuroFlow frame (peripheral-blood tubes only)
- **Out of frame (my reading).** The EuroFlow diagnostic tubes for neoplasms (ALOT, BCP-ALL, T-ALL, AML/MDS, PCD,
  B-CLPD, T-CLPD, NK-CLPD; van Dongen 2012).
- **If admitted,** these tubes pass R3, with R5 not evaluated (up to +7):
  - T-CLPD 1 (7/8; CD7 absent), 2 (7/8; CCR7 absent) and 4 (7/7)
  - NK-CLPD 2 (8/8)
  - B-CLPD 3 (8/8), 4 (8/8) and 5 (6/7; CD62L absent)
- **Not examined.** PNH panels.

#### C17. Rows where R3 was not computed
- 097 (platelets) and 100 (neutrophils): R3 not computed; they fail R5.
- 110: R3 not computed; it fails R2.
- Several R3 failures list "not itemized": I recorded only the percentage, which is well below 80%.

#### C18. Bibliographic notes
- OMIP-119's DOI is indexed as 10.1002/cytoa.70001 (probably cyto.a.70001).
- OMIP-044 was reprinted as a correction: Mair 2019, Cytom A 95:925, https://doi.org/10.1002/cyto.a.23854.
- OMIP-056 has a corrigendum: Cytom A 97:199.
- Not OMIPs: Neagoe 2016 and a 2023 Tárnok editorial matched the search but are not panels. The 2026 "Publication
  Guidelines for OMIPs" is not a panel either.

### Before the draw
Decide these readings first: C1–C4, C6, C7 and C13.

Three supplements can change n and the indices:
- Streitz 2013 Additional file 1 (C8)
- OMIP-102 Online Figure 14 (C9)
- OMIP-036 Online Table 2 (C5)

Reading them means downloading supplementary files, which needs your permission.

The draw `numpy.random.default_rng(20261215).choice(n, size=min(6,n), replace=False)` should run on whichever list is
final.
