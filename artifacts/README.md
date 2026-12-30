# Published research artifacts

These tables cover the historical experiment: 50 real originals, 350 real variants, 100 synthetic originals, and 700 synthetic variants for each of three OCR model families. Seven transformations were used: T01 low illumination, T02 high illumination, T03 Gaussian blur, T04 motion blur, T05 rotation, T06 perspective distortion, and T08 resolution reduction. Every historical variant has mild severity; T07 specular glare was not part of this experiment.

## Contents

| Directory | Contents |
| --- | --- |
| `datasets` | Synthetic ground truth; public metadata for all four datasets; effective transformation settings |
| `results` | 3,600 per-image metric rows, 3,600 benchmark rows, and coverage audit |
| `summaries` | Means by dataset, transformation, and individual document field |
| `statistics` | Existing historical descriptive, bootstrap, Friedman, and Wilcoxon-Holm tables |
| `figures` | Descriptive transformation comparisons and computational performance plots |

The 800 synthetic images are distributed as two ZIP files in [Research artifacts v1](https://github.com/FACITEC-INV/ocr-evaluation/releases/tag/research-artifacts-v1). Extract the 100 originals and 700 variants into separate directories. Archive filenames match the synthetic ground truth and metadata.

## Data dictionary

`S0001` and `R0001` are newly assigned public identifiers, not source UUIDs or identity-document numbers. `origin_id` links each variant to its original. Real source filenames and the mapping back to private identifiers are not published.

In metric tables, the seven field-name columns contain **numerical NED**, never recognized or reference text. `EMA_<field>` is 100 for an exact normalized match and zero otherwise. Overall and category EMA are percentages of correctly matched fields, not the percentage of completely correct documents. Lower NED and higher EMA are better.

`inference_time_s` is recorded server inference time. Historical GPU columns ending in `_mb` represent MiB and are device observations rather than process-exclusive memory. Source file paths, raw OCR, HTTP bodies, and free-text error messages are omitted. `valid` records whether a benchmark has usable measurements.

Real data publication includes numerical evaluation results and geometry only. No real images, document values, OCR text, source filenames, UUIDs, image hashes, or private paths are included. Synthetic ground truth contains fabricated document values from the synthetic experiment.

## Reproducibility and limitations

Metadata includes actual image width/height, explicit origin links, transformation code/severity, and recovered effective parameters. The user-provided configuration screenshot confirms base experiment seed **42** for the 50 real originals and their 350 variants, with PNG output and quality 90. See `datasets/real_experiment_configuration.json`. The user also confirmed base seed **42** for the synthetic experiment (100 originals and 700 variants); see `datasets/synthetic_experiment_configuration.json`. Per-image generation seeds remain empty and marked `not_recovered`: deriving them also requires the original document/variant processing order, which was not verified. No per-image seed is inferred from the new public identifiers. The accessible generator database and ZIPs did not match the experiment's image identifiers. The author confirmed model versions DeepSeek-OCR 2, MinerU2.5-Pro, and PaddleOCR-VL-1.6 and their Hugging Face identifiers, recorded in `model_registry.json`. Version labels were updated without changing measurements or statistical values. Immutable weight commit revisions were not recorded.

Existing raw test statistics are retained with free-text notes omitted. Primary multiplicity corrections are aligned with the complete supplement: Holm across 12 Overall Friedman tests and across 36 Overall Wilcoxon comparisons. The results are 12/12 and 32/36 significant, respectively. Exploratory Friedman tests remain unadjusted, and exploratory Wilcoxon Holm families contain three pairs each. Descriptive values and bootstrap intervals were not recalculated. `statistics/multiple_testing_manifest.json` records provenance and correction-family completeness. The historical analysis uses origin clusters for augmented/combined inference. Transformation summaries and figures are descriptive and do not add new significance claims. For recorded notes, methods, and limitations use the evaluation documentation and retain the private original reports.

Rebuild the public tables from private experiment inputs:

```sh
python evaluation/export_research_artifacts.py --experiments /private/experiments --output /public/artifacts --statistics /private/statistical_run --image-archives /public/release_files --real-experiment-seed 42 --synthetic-experiment-seed 42
```

Render figures:

```sh
python -m pip install -r requirements-figures.txt
python evaluation/plot_research_results.py --artifacts artifacts --output artifacts/figures
```

The exporter accepts only defined numerical metrics and transformation parameter keys. Recheck contents before publishing a new input collection; source-type labels alone do not establish that arbitrary new data are synthetic.
