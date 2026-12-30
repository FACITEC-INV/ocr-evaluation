# Figure validation

Status: PASSED.

Numeric comparisons: 1584.
Maximum absolute difference: 2.8421709430404007e-14.
Tolerances: atol=1e-10, rtol=1e-09.

All 144 origin-level model/subset/metric/category records were checked against the per-origin observations, existing descriptions, existing confidence intervals, and consolidated means.

Original/augmented/combined origin sizes are 1/7/8. Real datasets have 50 independent origins per model; synthetic datasets have 100. All models have identical image/origin/transform pairings. Combined observations were assembled only from the four base datasets.

No OCR inference, recognition metric recalculation, bootstrap resampling, or new significance testing was performed. Only arithmetic means of existing numerical image metrics were calculated for validation and export.

Boxplot quartiles and min/max whiskers were reused from origin-level descriptions and independently checked with linear sample quantiles. Error bars use the existing cluster bootstrap intervals, never SD or SEM.

Input hashes were unchanged. Three separate complete figures were exported in PNG (600 DPI, white background), PDF, and SVG at 180 x 130 mm. Only public pseudonymous origin IDs were exported.

Font: Times New Roman (times.ttf).

## Limitations

Model release names and Hugging Face identifiers follow the author-confirmed registry. Immutable weight commit revisions were not recorded. Existing intervals and statistics are reused as recorded; no new inferential claims are made. The manifest records their provenance. SVG preserves editable text and requires the recorded font for identical rendering.
