# Standalone synthetic image generation

Extracted and adapted from OCR Dataset Laboratory under its MIT license. See `LICENSE`, `fonts/LICENSE.txt`, and `provenance.json`. The database, web application, personal documents, private configuration, and storage were not copied.

Install into a separate Python 3.12 environment:

```sh
python -m pip install -r requirements-generation.txt
python -m generation generate --count 100 --seed 42 --output /private/new_synthetic_run
```

This creates **a new dataset**, with an original marked experimental layout and seven mild transformations per original. It exports English ground truth, per-image seeds, dimensions, configuration, and software versions. The seed rule is `(base_seed + document_index * 100003 + variant_index) mod 2**32`. Labels and the mandatory synthetic invalidity watermark remain Spanish because they form part of the document content.

## Historical experiment

The released historical originals use a different background/layout. The user confirmed historical base experiment seed 42. The full historical template, per-image seeds, and exact environment were not recovered from the accessible generator database or exports. The local Docker data volume was unavailable during extraction. The new generation command does **not** claim to recreate those original images.

The historical augmented metadata contains the actual seven deterministic operations and their effective parameters. After extracting the original-image release archive:

```sh
python -m generation replay --originals /path/to/originals/images --metadata artifacts/datasets/synthetic_augmented_metadata.csv --output /private/replayed_variants
```

Replay uses the recorded parameter values and an execution seed of zero. This is not a recovered historical seed: the selected fixed-parameter brightness, blur, rotation, perspective, and resolution operations do not depend on random draws. Replay excludes extra watermark painting because the published originals already carry a synthetic invalidity mark.

Compare decoded pixels rather than assuming identical PNG bytes across encoder/library versions. Validation results are recorded in `artifacts/replay_validation.json`.
