# Publication review

Date: 2026-12-30

## Scope

A fresh repository contains the three OCR backends, three batch clients, and evaluation/statistics tools. Four nested Git histories were removed. No historical commits are imported.

## Language

Source identifiers, comments, messages, documentation, and structured OCR fields use English. Spanish document labels are retained to recognize Spanish-language identity documents. Legacy input aliases are isolated in `mediciones/legacy_schema.py`. Historical experiment paths, filenames, and workbook sheet names remain compatibility literals. Existing local datasets are unchanged.

## Publication contents

The initial commit contains only reviewed Python source, Markdown documentation, the evaluation requirements, and publication exclusion rules. Images, ground truth, experiment data, OCR outputs, spreadsheets, environment files, credentials, caches, model weights, and previous Git histories are excluded. The default client address is loopback. Commit metadata uses a GitHub noreply email.

## Validation

- All Python source files parse successfully.
- 21 unit and synthetic integration tests pass.
- English field contracts pass for all three parsers and mocked batch clients.
- Legacy and English CSV input produce the same NED/EMA result on synthetic data.
- Ambiguous mixed-schema CSV headers are rejected.
- Historical benchmark identifiers remain readable.
- Publication file paths and contents are reviewed for secrets and local identifiers.

No GPU model loading, real inference, or deployment is validated by these checks. Generated outputs and terminal logs can contain personal information and must remain private.
