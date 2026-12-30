# Publication recognition figures

Three independent four-panel figures are generated from the existing public experimental results. All complete figures use a 180 x 130 mm canvas, a white background, and consistent author-confirmed model version labels and colors.

## Setup and execution

From the repository root, install the figure requirements in a Python environment:

```sh
python -m pip install -r requirements-figures.txt
python publication_figures/generate_figures.py --artifacts artifacts --output publication_figures
```

The existing evaluation environment supplies NumPy and Pillow. Matplotlib also installs these dependencies. A separate optional output directory is supported. Input artifacts are read only; outputs may not overlap the input artifact tree. Run from any working directory by using the script's absolute path; omitted input/output arguments default to the repository locations.

## Figures

| Name | Contents |
| --- | --- |
| `figure_03_overall_recognition` | Original, Augmented, and Combined origin-level means with existing 95% cluster bootstrap confidence intervals |
| `figure_04_source_level_distributions` | Combined origin-level boxplots: median, Q1/Q3, and observed min/max whiskers |
| `figure_s01_category_recognition` | Combined origin-level means for Text, Dates, and ID; no error bars or significance annotations |

Each figure has four panels: real NED, synthetic NED, real EMA, and synthetic EMA. Each complete figure is exported separately as a **600 DPI PNG**, a vector PDF, and an editable-text SVG. Raster exports are approximately 4251 x 3070 pixels; their recorded resolution is approximately 600 DPI, allowing for PNG metadata rounding. Vector documents retain the 180 x 130 mm page size. PDF fonts are embedded as TrueType; SVG text remains editable and requires the selected font for identical rendering.

Times New Roman is selected when installed. DejaVu Serif is the explicit fallback. The manifest records the actual family and font filename. NED panels within each figure share a range starting at zero and extending far enough to contain every value, interval, or observed whisker, within [0,1]. All EMA panels use [0,100].

## Data sources and analysis unit

- `artifacts/results/per_image_metrics.csv`: existing per-image numerical NED/EMA and public origin links.
- `artifacts/statistics/descriptive_statistics.csv`: existing origin-level means, quantiles, and extremes.
- `artifacts/statistics/bootstrap_confidence_intervals.csv`: existing origin-level mean confidence intervals.
- `artifacts/summaries/by_dataset.csv`: independent consolidation check.

Only `level=origin` statistics are used. Original datasets contain one image per origin, Augmented seven, and Combined eight. There are 50 real and 100 synthetic independent origins per model. Combined is assembled only from the four base datasets, avoiding duplicate Combined rows.

The model labels are DeepSeek-OCR 2, MinerU2.5-Pro, and PaddleOCR-VL-1.6, as confirmed by the experiment author. The shared `model_registry.json` records their Hugging Face identifiers and legacy aliases. Immutable weight commit revisions were not recorded.

The script validates all 144 origin-level model/subset/metric/category combinations against arithmetic means of existing image metrics, source descriptions, existing confidence intervals, and consolidated means. It does not rerun OCR, recalculate recognition metrics from text, resample bootstrap intervals, or perform new significance tests. Counts, pairings, finite values, ranges, duplicate records, origin sizes, and the seven distinct variant codes are checked before drawing.

Source-level boxplot observations are the arithmetic means of the eight existing image metrics for each origin and model. Existing origin-level quartiles and min/max values are reused with `matplotlib.bxp`, after checking against those observations using linear sample quantiles. Min/max whiskers are not Tukey fences. Individual augmented images are never treated as independent observations.

## Outputs and reproducibility

```text
publication_figures/
  generate_figures.py
  test_generate_figures.py
  README.md
  validation_report.md
  manifest.json
  data/
    overall_recognition_ci.csv
    source_level_recognition.csv
    source_level_boxplot_statistics.csv
    category_recognition.csv
  figures/
    figure_03_overall_recognition.{png,pdf,svg}
    figure_04_source_level_distributions.{png,pdf,svg}
    figure_s01_category_recognition.{png,pdf,svg}
```

The four CSVs contain 36 overall mean/CI rows, 450 Combined origin observations, 12 boxplot summaries, and 36 category means. Values use 17 significant digits; display styling does not round the stored source data. `bootstrap_seed` and `bootstrap_iterations` refer to the existing interval calculation, not document-generation seeds. EMA is a percentage of exact field matches, not the percentage of completely correct documents.

`manifest.json` records relative input paths and SHA-256 hashes (text line endings normalized to LF for portability across Git checkouts), package versions, the script hash, font selection, dimensions, colors, statistical provenance, validation results, and the nine exported figure hashes. `validation_report.md` explains the checks and their numerical tolerance (`atol=1e-10`, `rtol=1e-9`). Input hashes and raw byte hashes are checked again after export, so even a line-ending-only input change during execution is detected.

Invalid or insufficient inputs cause a nonzero exit and a failed validation report; missing observations or intervals are never replaced. If a previous run's images already exist, a failed validation does not regenerate them; use the report and manifest to identify the last valid run.

Public pseudonyms are preserved. No real image, ground truth, recognized text, private source identifier, or absolute personal path is exported. The reviewed CSV/PNG/PDF outputs are explicitly versioned with this implementation. The general generated-file exclusions continue to protect other local outputs; selecting any new publication files requires explicit review.

Run focused tests with the figure dependencies installed:

```sh
python -m unittest discover -s publication_figures -p 'test_*.py' -v
```
