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
| `dev/DeepseekOcr` | DeepSeek-OCR-2 service and local inference script |
| `dev/MinerU` | MinerU2.5-Pro-2605 service and local inference script |
| `dev/PaddleOcr` | PaddleOCR-VL 1.6 service and local inference script |
| `test_deepseekocr`, `test_mineru`, `test_paddleocr` | Batch OCR and benchmark clients |
| `mediciones` | NED, exact match accuracy, benchmark consolidation, and paired statistics |

See [service instructions](dev/README.md) and [evaluation instructions](mediciones/README.md).
Use separate Python environments for the three inference backends. GPU dependencies must be installed and validated on the target inference server.

## Client and evaluation setup

```sh
python -m pip install -r requirements-evaluation.txt
python -m unittest discover -s mediciones -p 'test_*.py' -v
python test_deepseekocr/batch_ocr_to_csv.py --input /path/to/private/images --output /path/to/private/results --api-url http://127.0.0.1:8000/ocr/
```

Each client makes one request per image for both OCR and benchmark metrics. Supply private input files locally; no dataset is distributed.

## Language and historical data

Source identifiers, comments, messages, documentation, and new structured OCR field names use English. Spanish document label strings remain in parsers because the source documents are in Spanish. `mediciones/legacy_schema.py` converts historical Spanish CSV headers to English at the input boundary and rejects ambiguous mixed headers.

The English schema is `filename`, `surnames`, `given_names`, `date_of_birth`, `place_of_birth`, `expiration_date`, `sex`, and `document_number`. API consumers must use the English field names. Historical experiment directory names, result filenames, and workbook sheet names are retained as data format compatibility literals; existing local datasets and reports are not rewritten.

## Data privacy

The repository lives in its own `ocr-evaluation` directory. Keep private images, ground truth, OCR responses, and experiment outputs outside that directory. The `.gitignore` excludes common local inputs, generated data, credentials, environments, logs, model weights, and Python caches.

Clients default to the loopback address; use `--api-url` to select your own server. OCR responses and generated reports can contain personal information. Keep outputs and terminal logs private. Restrict server access to trusted users; the example services do not implement authentication.

## Validation limits

Unit tests cover evaluation formulas, report exports, benchmark coverage, pairing, and statistical procedures. Local parser and mocked-client checks can validate data contracts without loading models. GPU inference, model downloads, and deployment require separate validation on the target server.
