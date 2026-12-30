# OCR Evaluation

Local OCR services, batch clients, and reproducible evaluation tools for identity documents.

## Local workspace

```text
workspace/
  ocr-evaluation/  # Git repository: source code and documentation
  experimento/    # Private datasets and reports, outside Git
```

Run all commands below from `ocr-evaluation`. The experiment tools default to the sibling `../experimento` directory; `--experiments` selects another location.

## Projects

| Directory | Purpose |
| --- | --- |
| `dev/DeepseekOcr` | DeepSeek-OCR 2 service and local inference script |
| `dev/MinerU` | MinerU2.5-Pro service and local inference script |
| `dev/PaddleOcr` | PaddleOCR-VL-1.6 service and local inference script |
| `test_deepseekocr`, `test_mineru`, `test_paddleocr` | Batch OCR and benchmark clients |
| `evaluation` | NED, exact match accuracy, benchmark consolidation, paired statistics, publication export, and figures |
| `generation` | Standalone synthetic rendering and deterministic transformation replay |

See [service instructions](dev/README.md) and [evaluation instructions](evaluation/README.md).
Use separate Python environments for the three inference backends. GPU dependencies must be installed and validated on the target inference server.

## Evaluated model versions

The experiment author confirmed these versions and Hugging Face identifiers. [model_registry.json](model_registry.json) is the shared source for evaluation and figure labels; old family names remain accepted as input aliases. Immutable weight commit revisions were not recorded.

| Code | Model version | Hugging Face identifier |
| --- | --- | --- |
| DS | DeepSeek-OCR 2 | `deepseek-ai/DeepSeek-OCR-2` |
| MU | MinerU2.5-Pro | `opendatalab/MinerU2.5-Pro-2605-1.2B` |
| PO | PaddleOCR-VL-1.6 | `PaddlePaddle/PaddleOCR-VL-1.6` |

## Client and evaluation setup

```sh
python -m pip install -r requirements-evaluation.txt
python -m unittest discover -s evaluation -p 'test_*.py' -v
python test_deepseekocr/batch_ocr_to_csv.py --input /path/to/private/images --output /path/to/private/results --api-url http://127.0.0.1:8000/ocr/
```

Each client makes one request per image for both OCR and benchmark metrics. Supply private input files locally or use the synthetic image release.

## Research data and generation

[Published artifacts](artifacts/README.md) include synthetic ground truth, metadata, per-image NED/EMA, per-field results, computational measurements, transformation summaries, statistical tables, and descriptive figures. Real-document data is limited to pseudonymous numerical results and geometry. The 800 synthetic images are available in the [research data release](https://github.com/FACITEC-INV/ocr-evaluation/releases/tag/research-artifacts-v1).

[Standalone generation and replay](generation/README.md) were extracted from OCR Dataset Laboratory. The base seed is confirmed as 42 for both the real-image and synthetic experiments from user-provided evidence and confirmation. Historical per-image seeds and the exact original synthetic template remain unverified; these limits are documented explicitly.

## Statistical supplement

[Complete supplementary tables](Supplementary_statistical_tables_complete.md) report primary Holm correction across 12 Friedman tests and 36 Wilcoxon comparisons, plus separately identified exploratory analyses. The statistical script and published test tables reproduce those families: 12/12 and 32/36 significant primary results.

## Publication figures

[Publication figure generator](publication_figures/README.md) exports three separate four-panel recognition figures as 600 DPI PNG files with a white background and 180 x 130 mm dimensions, plus PDF/SVG versions, the four plotted-data CSVs, and a validation/provenance manifest. It reuses the existing origin-level confidence intervals and descriptive statistics.

```sh
python publication_figures/generate_figures.py --artifacts artifacts --output publication_figures
```

## Language and historical data

Source identifiers, comments, messages, documentation, and new structured OCR field names use English. Spanish document label strings remain in parsers because the source documents are in Spanish. `evaluation/legacy_schema.py` converts historical Spanish CSV headers to English at the input boundary and rejects ambiguous mixed headers.

The English schema is `filename`, `surnames`, `given_names`, `date_of_birth`, `place_of_birth`, `expiration_date`, `sex`, and `document_number`. API consumers must use the English field names. Historical experiment directory names, result filenames, and workbook sheet names are retained as data format compatibility literals; existing local datasets and reports are not rewritten.

## Data privacy

The repository lives in its own `ocr-evaluation` directory. Keep private images, ground truth, OCR responses, and experiment outputs outside that directory. The `.gitignore` excludes common local inputs, generated data, credentials, environments, logs, model weights, and Python caches. Reviewed numerical tables and figures under `artifacts/` are explicitly versioned; the global exclusions still protect other local outputs.

Clients default to the loopback address; use `--api-url` to select your own server. OCR responses and generated reports can contain personal information. Keep outputs and terminal logs private. Restrict server access to trusted users; the example services do not implement authentication.

## Validation limits

Unit tests cover evaluation formulas, report exports, benchmark coverage, pairing, and statistical procedures. Local parser and mocked-client checks can validate data contracts without loading models. GPU inference, model downloads, and deployment require separate validation on the target server.
