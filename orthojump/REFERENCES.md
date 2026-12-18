# References

This page lists every method, dataset and software package this repository uses, with links. Where a licence or a
data provider asks for particular wording, that wording is given.

Everything was checked online on 15 December 2026:
- journals, volumes, pages and DOIs, against Crossref, DataCite or Europe PMC;
- code licences, against GitHub and PyPI;
- data licences, against each dataset's own record.

The six audited blood panels and the code links in the software table were added on 18 December 2026 and checked
the same way, against Crossref and GitHub.

Anything that could not be checked is marked *(not checked)*. If your work is used here and is missing or credited
wrongly, please write to the address in the [README](README.md).

## Methods compared with ProofPanel

- **SepSolve.** Borozan B, et al. Optimal marker genes for c-separated cell types with SepSolve. *Genome Research*
  35(12):2770–2780 (2025). https://doi.org/10.1101/gr.280637.125
  - Code: https://github.com/bborozan/SepSolve (MIT).
  - Here: every SepSolve result comes from a port of its LP to SciPy's HiGHS solver, run with SepSolve's own tuning
    workflow (`benchmarks/prior_methods/competitors.py`; its MIT notice is in
    [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).
- **PhenotypeCover (G-PC).** Hasanaj E, et al. Multiset multicover methods for discriminative marker selection.
  *Cell Reports Methods* 2(11):100332 (2022). https://doi.org/10.1016/j.crmeth.2022.100332
  - Code: https://github.com/euxhenh/phenotype-cover (MIT), built on https://github.com/euxhenh/multiset-multicover
    (MIT).
  - Here: `benchmarks/cytometry/cyto_outside.py` and `benchmarks/spatial_human/human_rivals.py`.
    - Part of its `fit` is re-run there; the notice is in THIRD_PARTY_NOTICES.md.
    - The panel size is set through the coverage, as in the authors' experiments
      (https://github.com/euxhenh/phenotype-cover-experiments).
- **CellCover (Johns Hopkins).** Ji L, et al. CellCover defines marker gene panels capturing developmental
  progression in neocortical neural stem cell identity. *eLife* 14:RP107531 (reviewed preprint 2025; version of
  record 2026). https://doi.org/10.7554/eLife.107531
  - Code: the `CellCover` package on PyPI (https://pypi.org/project/CellCover/; it needs Gurobi) and the R package
    https://github.com/lanlanji/CoveringPackage. Neither states a licence.
  - Here: run through its own package, in `cyto_outside.py` and `human_rivals.py`.
  - ProofPanel was called CellCover until version 0.3.0. It was renamed because the name belongs to this method.
- **SCMER.** Liang S, et al. Single-cell manifold-preserving feature selection for detecting rare cell populations.
  *Nature Computational Science* 1(5):374–384 (2021). https://doi.org/10.1038/s43588-021-00070-7
  - Code: https://github.com/KChen-lab/SCMER (MIT).
  - Here: `cyto_outside.py` and `benchmarks/cytometry2/c2_outside.py`.
- **SpaPROS.** Kuemmerle LB, et al. Probe set selection for targeted spatial transcriptomics. *Nature Methods*
  21(12):2260–2270 (2024). https://doi.org/10.1038/s41592-024-02496-z
  - Code: https://github.com/theislab/spapros (MIT).
  - Here: `benchmarks/atlas/atlas_spapros_job.py`.
- **scGeneFit.** Dumitrascu B, et al. Optimal marker gene selection for cell type discrimination in single cell
  analyses. *Nature Communications* 12:1186 (2021). https://doi.org/10.1038/s41467-021-21453-4
  - Code: https://github.com/solevillar/scGeneFit-python (MIT).
  - Here: `competitors.py` and `benchmarks/atlas/scgenefit_job.py`. A helper copied from its README carries its
    notice in THIRD_PARTY_NOTICES.md.
- **mRMR.** Peng H, Long F, Ding C. Feature selection based on mutual information criteria of max-dependency,
  max-relevance, and min-redundancy. *IEEE Transactions on Pattern Analysis and Machine Intelligence*
  27(8):1226–1238 (2005). https://doi.org/10.1109/TPAMI.2005.159
  - Written here, not copied. It scores mutual information minus the mean absolute Pearson correlation
    (`orthojump/proofpanel.py`, `benchmarks/hsi/run_hsi.py`).
- **Sequential forward selection with LDA (SFS-LDA).** Whitney AW. A direct method of nonparametric measurement
  selection. *IEEE Transactions on Computers* C-20(9):1100–1103 (1971). https://doi.org/10.1109/T-C.1971.223410
  - It is combined with Fisher's linear discriminant (see Prior work).
  - Written here, in `run_hsi.py`.
- **Filters.** ANOVA F, mutual information and random-forest importance run through scikit-learn (see Software).
- **HIPC standard panels.**
  - The panels were proposed in Maecker HT, McCoy JP, Nussenblatt R. Standardizing immunophenotyping for the Human
    Immunology Project. *Nature Reviews Immunology* 12:191–200 (2012). https://doi.org/10.1038/nri3158
  - The tubes as audited are Table 1 of Finak G, et al. Standardizing flow cytometry immunophenotyping analysis from
    the Human ImmunoPhenotyping Consortium. *Scientific Reports* 6:20686 (2016). https://doi.org/10.1038/srep20686
  - Here: `benchmarks/audits/hipc_audit.py`.
- **Six published blood panels**, audited on held-out donors on 16 December 2026 (`benchmarks/panel_audits/`).
  The HIPC T cell tube is cited in the entry above.
  - Mahnke YD, Beddall MH, Roederer M. OMIP-015: Human regulatory and activated T-cells without intracellular
    staining. *Cytometry A* 83(2):179–181 (2013). https://doi.org/10.1002/cyto.a.22230
  - Belkina AC, Snyder-Cappione JE. OMIP-037: 16-color panel to measure inhibitory receptor signatures from multiple
    human immune cell subsets. *Cytometry A* 91(2):175–179 (2017). https://doi.org/10.1002/cyto.a.22983
  - Hertoghs N, Schwedhelm KV, Stuart KD, McElrath MJ, De Rosa SC. OMIP-064: A 27-color flow cytometry panel to
    detect and characterize human NK cells and other innate lymphoid cell subsets, MAIT cells, and γδ T cells.
    *Cytometry A* 97(10):1019–1023 (2020). https://doi.org/10.1002/cyto.a.24031 (read in the author manuscript,
    PMC8485754)
  - Pierzchalski A, Zenclussen AC, Herberth G. OMIP-94: Twenty-four-color (thirty-marker) panel for deep
    immunophenotyping of immune cells in human peripheral blood. *Cytometry A* 103(9):695–702 (2023).
    https://doi.org/10.1002/cyto.a.24766
  - The EuroFlow SCID-RTE tube: van Dongen JJM, et al. *Frontiers in Immunology* 10:1271 (2019).
    https://doi.org/10.3389/fimmu.2019.01271; with Kalina T, et al. *Frontiers in Immunology* 11:371 (2020).
    https://doi.org/10.3389/fimmu.2020.00371

**Considered, not run.** Both are named in `benchmarks/cytometry/CANDIDATES_2026-12-10.md`.
- MiniMarS: Parikh D, et al. bioRxiv (2025). https://doi.org/10.1101/2025.07.14.664825
- RECOMBINE: Li X, Nguyen J, Korkut A. *Genome Research* 36(6):1221–1237 (2026). https://doi.org/10.1101/gr.280817.125
  - Code: https://github.com/korkutlab/recombine

## Datasets

No dataset is included in this repository. The benchmarks download each one from its source, under that source's
terms, and report results only.

### Single-cell RNA

- **Pancreas, human and mouse.** Baron M, et al. *Cell Systems* 3(4):346–360.e4 (2016).
  https://doi.org/10.1016/j.cels.2016.08.011
  - The original data are GEO GSE84133.
  - The files used are CAME's sample data: Liu X, Shen Q, Zhang S. *Genome Research* 33(1):96–111 (2023).
    https://doi.org/10.1101/gr.276868.122 (code https://github.com/XingyanLiu/CAME, MIT).
  - Here: `benchmarks/headtohead/prep.py`.
- **Mouse muscle.**
  - From scDeepSort's training data (`train/mouse/mouse_Muscle1102_*`): Shao X, et al. *Nucleic Acids Research*
    49(21):e122 (2021). https://doi.org/10.1093/nar/gkab775
  - Files: https://github.com/ZJUFanLab/scDeepSort (GPL-3.0).
  - The underlying atlas is probably the Mouse Cell Atlas: Han X, et al. *Cell* 172(5):1091–1107.e17 (2018).
    https://doi.org/10.1016/j.cell.2018.02.001 *(not checked: scDeepSort does not say)*
  - Here: `benchmarks/headtohead/fresh.py`.
- **PBMC 68k (reduced).** Zheng GXY, et al. *Nature Communications* 8:14049 (2017).
  https://doi.org/10.1038/ncomms14049
  - The copy used is the one packaged in scanpy (`scanpy.datasets.pbmc68k_reduced`).
  - Here: `fresh.py`.
- **PBMC 3k.** 10x Genomics, "3k PBMCs from a Healthy Donor".
  - Licence: CC BY 4.0 *(seen in a search listing only)*.
  - The copy used is `example-dataset/pbmc3k.h5ad` in https://github.com/chanzuckerberg/cellxgene.
  - Here: `benchmarks/pbmc_panels.py`.
- **Human kidney.** Stewart BJ, et al. *Science* 365(6460):1461–1466 (2019). https://doi.org/10.1126/science.aat5031
- **Mouse lung.** Tabula Muris Consortium. *Nature* 583(7817):590–595 (2020).
  https://doi.org/10.1038/s41586-020-2496-1
- **Fetal gut.** Elmentaite R, et al. *Developmental Cell* 55(6):771–783.e5 (2020).
  https://doi.org/10.1016/j.devcel.2020.11.010
- **The three atlases above** come from CZ CELLxGENE Discover (CC BY 4.0): CZI Cell Science Program, Abdulla S, et
  al. *Nucleic Acids Research* 53(D1):D886–D900 (2025). https://doi.org/10.1093/nar/gkae1142
  - CELLxGENE's attribution, per dataset: "Publication: [DOI] Dataset Version: [file] curated and distributed by CZ
    CELLxGENE Discover in Collection: [collection]".
  - Kidney: file https://datasets.cellxgene.cziscience.com/38c99c2a-e9f1-49a7-a83a-95d45c4eccb1.h5ad, collection
    https://cellxgene.cziscience.com/collections/120e86b4-1195-48c5-845b-b98054105eec
  - Lung: file https://datasets.cellxgene.cziscience.com/e67a08e2-96fc-4244-b8a3-fca092b22f77.h5ad, collection
    https://cellxgene.cziscience.com/collections/0b9d8a04-bb9d-44da-aa27-705bb65b54eb
  - Fetal gut: file https://datasets.cellxgene.cziscience.com/f3e9fca9-ae11-42fa-a081-8ab3ad796367.h5ad, collection
    https://cellxgene.cziscience.com/collections/17481d16-ee44-49e5-bcf0-28c0780d8c4a
  - Here: `benchmarks/atlas/atlas_lib.py`.
- **The CITE-seq example bundled with scGeneFit.** Stoeckius M, et al. *Nature Methods* 14(9):865–868 (2017).
  https://doi.org/10.1038/nmeth.4380
  - Here: `benchmarks/atlas/w2_scgenefit.py`.

### Spatial

- **Mouse brain MERFISH (Zhuang-ABCA-1 to 4).** Zhang M, et al. Molecularly defined and spatially resolved cell atlas
  of the whole mouse brain. *Nature* 624:343–354 (2023). https://doi.org/10.1038/s41586-023-06808-9
  - Cell-type labels: Yao Z, et al. *Nature* 624:317–332 (2023). https://doi.org/10.1038/s41586-023-06812-z
  - Data: Allen Brain Cell Atlas (RRID:SCR_024440), CC BY 4.0.
  - Here: `benchmarks/spatial/fetch_zhuang.py`.
- **Carotid plaque Xenium.** Pauli J, et al. Single cell spatial transcriptomics integration deciphers the
  morphological heterogeneity of atherosclerotic carotid arteries. *Nature Communications* 16:11282 (2025).
  https://doi.org/10.1038/s41467-025-67679-4
  - Data: Garger D, et al. (Helmholtz Zentrum München), Zenodo https://doi.org/10.5281/zenodo.17526248, CC BY 4.0.
  - Here: `benchmarks/spatial_human/fetch_human.py`.
- **Human skin MERFISH.** Restrepo P, et al. Single-cell spatial transcriptomic analysis of human skin anatomy.
  *Nature Genetics* 58(4):903–915 (2026). https://doi.org/10.1038/s41588-026-02552-8
  - Data: Zenodo https://doi.org/10.5281/zenodo.16795569, CC BY 4.0. The record asks users to cite the paper.
  - Here: `benchmarks/firstcuts/skin_lib.py`.
- **SEA-AD caudate Xenium.** A comparison kept inside its preregistration; no claim rests on it.
  - Data: Allen Institute, release SEA-AD-CaH-Xenium 20261201, CC BY-NC 4.0 (noncommercial use only).
  - SEA-AD: Gabitto MI, et al. *Nature Neuroscience* 27(12):2366–2383 (2024).
    https://doi.org/10.1038/s41593-024-01774-5
  - Labels: MapMyCells (RRID:SCR_024672).
  - The release asks for this line: "Research reported here was supported by the National Institute On Aging of the
    National Institutes of Health under Award Number U19AG060909."
  - Here: `fetch_human.py`.

### Cytometry and protein

- **Levine_32dim.** Levine JH, et al. *Cell* 162(1):184–197 (2015). https://doi.org/10.1016/j.cell.2015.05.047
  - Obtained through HDCytoData (https://github.com/lmweber/HDCytoData; MIT; ExperimentHub EH2240), cited as its
    README asks: Weber LM, Soneson C. *F1000Research* 8:1459 (2019). https://doi.org/10.12688/f1000research.20210.2
  - See also Weber LM, Robinson MD. *Cytometry A* 89(12):1084–1096 (2016). https://doi.org/10.1002/cyto.a.23030
  - Here: `benchmarks/cytometry/fetch_levine.py`.
- **Samusik_all.** Samusik N, et al. *Nature Methods* 13(6):493–496 (2016). https://doi.org/10.1038/nmeth.3863
  - Obtained through HDCytoData (EH2246).
  - Here: `benchmarks/cytometry2/fetch_samusik.py`.
- **ALS spectral flow cytometry.** Michaelis T, et al. Autoimmune response to C9orf72 protein in amyotrophic lateral
  sclerosis. *Nature* 647:970–978 (2025). https://doi.org/10.1038/s41586-025-09588-6
  - Data: Zenodo https://doi.org/10.5281/zenodo.16749283, CC BY 4.0.
  - Here: `benchmarks/cytometry3/label_als.py`.
- **PBMC CITE-seq antibody counts.** Hao Y, et al. Integrated analysis of multimodal single-cell data. *Cell*
  184(13):3573–3587.e29 (2021). https://doi.org/10.1016/j.cell.2021.04.048
  - Data: GEO GSE164378.
  - Here: `benchmarks/audits/fetch_hao.py`, and the panel audits in `benchmarks/panel_audits/`.
- **10x pbmc_10k_protein_v3.** Only its list of antibodies was read. Licence *(not checked)*.
  - Here: `benchmarks/audits/HIPC_TUBES_COVERAGE_2026-12-11.md`.
- **Malaria CD4 workspaces** (inspected and set aside). Nalubega M, et al. *Journal of Infectious Diseases*
  233(4):e891–e901 (2026). https://doi.org/10.1093/infdis/jiag115
  - Data: Zenodo https://doi.org/10.5281/zenodo.17567448, CC BY 4.0.
  - Here: `benchmarks/cytometry3/workspaces.py`.

### Tabular, signal and other data

The UCI datasets are CC BY 4.0, and each is cited with its UCI DOI.

- **Gas sensor drift.** Vergara A (2012). Gas Sensor Array Drift Dataset. UCI Machine Learning Repository.
  https://doi.org/10.24432/C5RP6W
  - Paper: Vergara A, et al. *Sensors and Actuators B* 166–167:320–329 (2012).
    https://doi.org/10.1016/j.snb.2012.01.074
  - Here: `benchmarks/fields/data.py`.
- **Human activity.** Reyes-Ortiz J, Anguita D, Ghio A, Oneto L, Parra X (2013). Human Activity Recognition Using
  Smartphones. UCI Machine Learning Repository. https://doi.org/10.24432/C54S4K
  - Here: `data.py`.
- **Steel plate faults.** Buscema M, Terzi S, Tastle W (2010). Steel Plates Faults. UCI Machine Learning Repository.
  https://doi.org/10.24432/C5J88N
  - Here: `benchmarks/steel/run_steel.py` and `benchmarks/steelfix/fetch_steelfix.py`.
- **Mice Protein Expression.** Higuera C, Gardiner K, Cios K (2015). UCI Machine Learning Repository.
  https://doi.org/10.24432/C50S3Z
  - Paper: *PLOS ONE* 10(6):e0129126 (2015). https://doi.org/10.1371/journal.pone.0129126
  - Here: `fetch_steelfix.py`.
- **RT-IoT2022.** Sharmila BS, Nagapadma R (2023). UCI Machine Learning Repository. https://doi.org/10.24432/C5P338
  - Paper: *Cybersecurity* 6 (2023). https://doi.org/10.1186/s42400-023-00178-5
  - Here: `fetch_steelfix.py`.
- **KEEL tables** (letter, satimage, texture, segment, penbased, vowel), cited as the KEEL site asks:
  Alcalá-Fdez J, Fernández A, Luengo J, Derrac J, García S, Sánchez L, Herrera F. KEEL Data-Mining Software Tool:
  Data Set Repository, Integration of Algorithms and Experimental Analysis Framework. *Journal of Multiple-Valued
  Logic and Soft Computing* 17(2–3):255–287 (2011).
  - Loaded through keel-ds (https://github.com/maicondallg/KeelDS).
  - Here: `benchmarks/keel/bench_keel.py` and `benchmarks/fits/fits.py`.
- **Hyperspectral scenes** (Indian Pines, Salinas, Pavia University).
  - They are the copies distributed with HybridSN: Roy SK, et al. *IEEE Geoscience and Remote Sensing Letters*
    17(2):277–281 (2020). https://doi.org/10.1109/LGRS.2019.2918719
  - Files: https://github.com/gokriznastic/HybridSN (MIT).
  - Indian Pines: Baumgardner MF, Biehl L, Landgrebe DA (2015). 220 Band AVIRIS Hyperspectral Image Data Set: June
    12, 1992. Purdue University Research Repository. https://doi.org/10.4231/R7RX991C (CC0)
  - Pavia University: courtesy of Prof. Paolo Gamba, University of Pavia *(as credited by the University of the
    Basque Country's hyperspectral page; not checked)*.
  - Here: `benchmarks/hsi/run_hsi.py`.
- **Tennessee Eastman process.** Downs JJ, Vogel EF. *Computers & Chemical Engineering* 17(3):245–255 (1993).
  https://doi.org/10.1016/0098-1354(93)80018-I
  - Data from the Braatz group: Chiang LH, Russell EL, Braatz RD. *Chemometrics and Intelligent Laboratory Systems*
    50(2):243–252 (2000). https://doi.org/10.1016/S0169-7439(99)00061-1
  - Also *Fault Detection and Diagnosis in Industrial Systems* (Springer, 2001).
    https://doi.org/10.1007/978-1-4471-0347-9
  - Here: `benchmarks/tep/tepdata.py`.
- **ASJP word lists.** Wichmann S, Holman EW, Brown CH, Dryer MS, Ran Q (eds.). The ASJP Database, version 21
  (2025).
  - CLDF edition: https://github.com/lexibank/asjp (CC BY 4.0). *The release used was not recorded.*
  - Glottocodes come from Glottolog, https://glottolog.org.
  - Here: `fits.py`.
- **scikit-learn's bundled datasets** (from UCI):
  - digits: Alpaydin E, Kaynak C (1998). https://doi.org/10.24432/C50P49
  - wine: Aeberhard S, Forina M (1992). https://doi.org/10.24432/C5PC7J
  - breast cancer: Wolberg W, Mangasarian O (1993). https://doi.org/10.24432/C5DW2B
  - Here: `benchmarks/general/general.py` and `fits.py`.

## Software

| Package | Citation | Licence | Code |
|---|---|---|---|
| NumPy | Harris CR, et al. *Nature* 585:357–362 (2020). https://doi.org/10.1038/s41586-020-2649-2 | BSD | https://github.com/numpy/numpy |
| SciPy (`linprog`, `milp`) | Virtanen P, et al. *Nature Methods* 17:261–272 (2020). https://doi.org/10.1038/s41592-019-0686-2 | BSD-3 | https://github.com/scipy/scipy |
| HiGHS (the solver inside SciPy) | Huangfu Q, Hall JAJ. *Mathematical Programming Computation* 10(1):119–142 (2018). https://doi.org/10.1007/s12532-017-0130-5 | MIT | https://github.com/ERGO-Code/HiGHS |
| scikit-learn | Pedregosa F, et al. *Journal of Machine Learning Research* 12:2825–2830 (2011). https://jmlr.org/papers/v12/pedregosa11a.html | BSD-3 | https://github.com/scikit-learn/scikit-learn |
| pandas | McKinney W. Proceedings of the 9th Python in Science Conference (2010). https://doi.org/10.25080/Majora-92bf1922-00a | BSD-3 | https://github.com/pandas-dev/pandas |
| anndata | Virshup I, et al. *Journal of Open Source Software* 9(101):4371 (2024). https://doi.org/10.21105/joss.04371 | BSD-3 | https://github.com/scverse/anndata |
| scanpy | Wolf FA, Angerer P, Theis FJ. *Genome Biology* 19:15 (2018). https://doi.org/10.1186/s13059-017-1382-0 | BSD-3 | https://github.com/scverse/scanpy |
| Leiden clustering (one exploratory script) | Traag VA, Waltman L, van Eck NJ. *Scientific Reports* 9:5233 (2019). https://doi.org/10.1038/s41598-019-41695-z | GPL (leidenalg, python-igraph) | https://github.com/vtraag/leidenalg, https://github.com/igraph/python-igraph |
| h5py | (no citation given by the project) | BSD-3 | https://github.com/h5py/h5py |
| rdata | Ramos-Carreño C, Rossi T. *Journal of Open Source Software* 9(104) (2024). https://doi.org/10.21105/joss.07540 | MIT | https://github.com/vnmabus/rdata |
| xarray | Hoyer S, Hamman J. *Journal of Open Research Software* 5(1):10 (2017). https://doi.org/10.5334/jors.148 | Apache-2.0 | https://github.com/pydata/xarray |
| FlowKit (with FlowIO, FlowUtils) | White S, et al. *Frontiers in Immunology* 12:768541 (2021). https://doi.org/10.3389/fimmu.2021.768541 | BSD-3 | https://github.com/whitews/FlowKit, https://github.com/whitews/FlowIO, https://github.com/whitews/FlowUtils |
| PyTorch (needed by SCMER) | Paszke A, et al. NeurIPS (2019). https://doi.org/10.48550/arXiv.1912.01703 | BSD | https://github.com/pytorch/pytorch |
| Gurobi (needed by the Johns Hopkins CellCover) | Gurobi Optimization, LLC. Gurobi Optimizer Reference Manual. https://www.gurobi.com | proprietary | closed source |

## Prior work the method builds on

- **Separating systems.**
  - Rényi A. On random generating elements of a finite Boolean algebra. *Acta Scientiarum Mathematicarum (Szeged)*
    22:75–81 (1961). There is no DOI.
  - Katona G. *Journal of Combinatorial Theory* 1(2):174–194 (1966). https://doi.org/10.1016/S0021-9800(66)80024-8
- **Test cover.**
  - Moret BME, Shapiro HD. *SIAM Journal on Scientific and Statistical Computing* 6(4):983–1003 (1985).
    https://doi.org/10.1137/0906067
  - De Bontridder KMJ, et al. *Mathematical Programming* 98:477–491 (2003). https://doi.org/10.1007/s10107-003-0414-6
- **Greedy set cover.**
  - Johnson DS. *Journal of Computer and System Sciences* 9(3):256–278 (1974).
    https://doi.org/10.1016/S0022-0000(74)80044-9
  - Chvátal V. *Mathematics of Operations Research* 4(3):233–235 (1979). https://doi.org/10.1287/moor.4.3.233
- **Greedy for submodular functions, and the online bound.**
  - Nemhauser GL, Wolsey LA, Fisher ML. *Mathematical Programming* 14:265–294 (1978).
    https://doi.org/10.1007/BF01588971
  - Leskovec J, et al. KDD 2007, 420–429. https://doi.org/10.1145/1281192.1281239
- **Sensor placement for fault diagnosis.** Model-based sensor placement for fault isolability is already posed as a
  minimal set cover over fault pairs. ProofPanel differs in learning its thresholds from recorded data and certifying
  each instance (`benchmarks/PREDICTIONS_headtohead.md`, line 730).
  - Krysander M, Frisk E. *IEEE Transactions on Systems, Man, and Cybernetics A* 38(6):1398–1410 (2008).
    https://doi.org/10.1109/TSMCA.2008.2003968
  - Rosich A. IFAC SAFEPROCESS 2012, *IFAC Proceedings Volumes* 45(20):391–396.
    https://doi.org/10.3182/20120829-3-MX-2028.00161 *(the repository says only "Rosich"; this paper is our best
    match)*
  - Daigle M, Roychoudhury I, Bregon A. PHM Europe 2014. https://doi.org/10.36001/phme.2014.v2i1.1545
- **Stability selection.** Meinshausen N, Bühlmann P. *Journal of the Royal Statistical Society B* 72(4):417–473
  (2010). https://doi.org/10.1111/j.1467-9868.2010.00740.x
- **Polyak step size** (`benchmarks/atlas/lagrangian_bound.py`). Polyak BT. *USSR Computational Mathematics and
  Mathematical Physics* 9(3):14–29 (1969). https://doi.org/10.1016/0041-5553(69)90061-5
- **The Kolmogorov-Smirnov gap**, which picks each knife cut in `orthojump/proofpanel.py`.
  - Kolmogorov A. *Giornale dell'Istituto Italiano degli Attuari* 4:83–91 (1933). There is no DOI.
  - Smirnov N. *Annals of Mathematical Statistics* 19(2):279–281 (1948). https://doi.org/10.1214/aoms/1177730256
- **Classifiers and statistics used in the code.**
  - Fisher RA. *Annals of Eugenics* 7(2):179–188 (1936). https://doi.org/10.1111/j.1469-1809.1936.tb02137.x
  - Breiman L. Random forests. *Machine Learning* 45:5–32 (2001). https://doi.org/10.1023/A:1010933404324
  - Breiman L, et al. *Classification and Regression Trees*. https://doi.org/10.1201/9781315139470
  - Ward JH. *Journal of the American Statistical Association* 58(301):236–244 (1963).
    https://doi.org/10.1080/01621459.1963.10500845
  - Kendall MG. *Biometrika* 30:81–93 (1938). https://doi.org/10.1093/biomet/30.1-2.81
  - Spearman C. *American Journal of Psychology* 15(1):72 (1904). https://doi.org/10.2307/1412159
  - Charikar MS. STOC 2002. https://doi.org/10.1145/509907.509965
  - Hendrycks D, Gimpel K. ICLR 2017. https://doi.org/10.48550/arXiv.1610.02136

## Corrections made while compiling this page

- **G-PC's description.** `benchmarks/headtohead/RESULTS.md` (line 80) described G-PC as "ILP set cover per cell
  type". It is Hasanaj et al.'s greedy multiset multicover over pairs of cell types. A dated note there now says so.
- **The Johns Hopkins CellCover's date.** The README dated it "eLife 2025". The reviewed preprint is from 2025 and the
  version of record from 2026, and the README now says so.
- **The LICENSE's third-party section.** It said that PhenotypeCover and scGeneFit run only through their own
  packages, but parts of both appear in benchmark scripts. LICENSE now says so. Their MIT notices, and SepSolve's, are
  in THIRD_PARTY_NOTICES.md.

## Not recorded in the repository

- the ASJP release used;
- the mirror URLs of the human-activity and gas-sensor files;
- whether the scDeepSort muscle data come from the Mouse Cell Atlas.
