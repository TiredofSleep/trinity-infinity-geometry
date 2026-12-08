# Spatial datasets checked (8 December 2026, metadata only; nothing downloaded)

A research agent read the web pages, S3 listings, file headers and two small manifests below. The Zhuang file names
and sizes were then re-read from the S3 listing here, and they match to the byte. The Shi 2023 file list was re-read
from its Zenodo record. Everything else is as the agent reported, with its sources.

| Dataset | Genes | Animals or donors (sections) | Cells | Labels in the public files (how made) | Matrix + labels | Access |
|---|---|---|---|---|---|---|
| **Zhang 2023**, Zhuang lab whole-brain MERFISH (ABC atlas) | 1,122 | 4 mice: ABCA-1 F 147 coronal, ABCA-2 M 66 coronal, ABCA-3 M 23 sagittal, ABCA-4 M 3 sagittal | 5,822,737 annotated (of 9.3 M after QC) | WMB taxonomy: 34 classes, 338 subclasses, 1,201 supertypes, 5,322 clusters (integration with the independent Allen scRNA-seq atlas, then kNN transfer) | 4,223,535,417 B | public S3, CC BY 4.0 |
| **Moffitt 2018**, MERFISH preoptic hypothalamus | 155 (+ Fos, 5 blanks) | 36 mice (12 slices naive, 4 behaviour) | 1,027,848 | Cell_class, 16 values incl. "Ambiguous"; Neuron_cluster_ID, about 70 clusters (clustering of the MERFISH data itself) | 1,031,419,408 B | Dryad, CC0; scripted requests refused (401 or 403), so browser only |
| He 2022, CosMx NSCLC | 960 | 5 patients (8 sections) | > 800,000 | none in the flat files (18 types claimed; method unverified) | 1,668,248,455 B | form-gated page; no licence stated |
| Yao 2023, Allen MERFISH | 500 | 1 mouse (59) | 3,938,808 | same taxonomy (correlation mapping) | 8,646,203,374 B | S3, CC BY-NC 4.0 |
| Zhang 2021, MERFISH MOp | 254 | 2 mice (64 in all) | about 300,000 | 23 subclasses, 95 clusters (own clustering) | unverified (host timed out) | Brain Image Library |
| Janesick 2023, Xenium breast | 313 | 1 labelled donor (2 serial sections) | 167,885 per section | transfer from scFFPE-seq of the same block | about 44 MB | 10x CDN; licence unverified |
| Shi 2023, STARmap PLUS | 1,022 | 3 mice (20 slices: 3 sagittal from 1 male; 16 coronal and 1 spinal cord from females) | 1,099,408 | 26 main types (Harmony integration with scRNA-seq); 230 subtypes (own clustering) | raw matrices about 2.25 GB + metadata 0.20 GB + clusters 0.13 GB | Zenodo 8327576, CC BY-NC-ND 4.0 |

Zhang 2023 files (release 20230830 matrices, 20241115 metadata), under
`https://allen-brain-cell-atlas.s3.us-west-2.amazonaws.com/`:

| file | bytes |
|---|---|
| expression_matrices/Zhuang-ABCA-1/20230830/Zhuang-ABCA-1-raw.h5ad | 1,193,452,436 |
| expression_matrices/Zhuang-ABCA-2/20230830/Zhuang-ABCA-2-raw.h5ad | 520,384,543 |
| expression_matrices/Zhuang-ABCA-3/20230830/Zhuang-ABCA-3-raw.h5ad | 658,305,677 |
| expression_matrices/Zhuang-ABCA-4/20230830/Zhuang-ABCA-4-raw.h5ad | 64,247,492 |
| metadata/Zhuang-ABCA-1/20241115/views/cell_metadata_with_cluster_annotation.csv | 871,047,338 |
| metadata/Zhuang-ABCA-2/20241115/views/cell_metadata_with_cluster_annotation.csv | 376,180,083 |
| metadata/Zhuang-ABCA-3/20241115/views/cell_metadata_with_cluster_annotation.csv | 489,287,971 |
| metadata/Zhuang-ABCA-4/20241115/views/cell_metadata_with_cluster_annotation.csv | 50,545,200 |
| metadata/Zhuang-ABCA-1/20241115/gene.csv | 84,677 |
| **total** | **4,223,535,417** |

The metadata columns (from the ABC atlas tutorial) include cell_label, brain_section_label, donor_label, donor_sex,
high_quality_transfer, class, subclass, supertype and cluster.

Not checked here: whether Shi 2023's metadata gives a mouse for every slice (needed for held-out animals), and
whether CosMx's Giotto object holds labels.

Sources (the agent's):
- Moffitt: datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.8t8s248; PMC6482113; the Bioconductor MerfishData
  vignette.
- CosMx: brukerspatialbiology.com NSCLC FFPE dataset page; the nanostring-public-share S3 listing (prefix SMI/).
- Zhang 2023: PMC10719103; alleninstitute.github.io/abc_atlas_access (Zhuang tutorial, Zhuang-ABCA-1 description,
  WMB taxonomy); the allen-brain-cell-atlas S3 listing.
- Yao 2023: abc_atlas_access MERFISH-C57BL6J-638850 description.
- Zhang 2021: PMC8494645.
- Janesick 2023: PMC10730913.
- Shi 2023: PMC10709140; zenodo.org/api/records/8327576.
