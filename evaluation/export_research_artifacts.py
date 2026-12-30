"""Export reviewed synthetic data and pseudonymous numerical research results."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd
from PIL import Image

from legacy_schema import LEGACY_FIELDS, english_columns

FIELDS = list(LEGACY_FIELDS.values())[1:]
NED = ["ned_text", "ned_dates", "ned_id", "ned_overall"]
EMA = ["EMA_text", "EMA_dates", "EMA_id", "EMA_overall"]
FIELD_METRICS = [*FIELDS, *["EMA_" + f for f in FIELDS]]
METRICS = NED + EMA + FIELD_METRICS
DATASETS = {"original": "real_original", "aumentada": "real_augmented",
            "sintetico": "synthetic_original", "sintetico_aum": "synthetic_augmented"}
from model_registry import MODELS, MODEL_IDS, REGISTRY, canonical_model_columns
TIMING = ["load_time_s", "gpu_load_peak_mb", "inference_time_s", "gpu_inference_peak_mb"]
PARAMETER_KEYS = {"value", "standard_deviation", "kernel_size", "matrix", "output_size",
                  "corner_displacement_fraction", "corner_displacement_pixels", "reference_length",
                  "source_corners", "destination_corners"}


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig") as stream:
        header = stream.readline()
    try:
        separator = csv.Sniffer().sniff(header, delimiters=",;\t").delimiter
    except csv.Error:
        separator = ","
    return english_columns(pd.read_csv(path, sep=separator, dtype=str, keep_default_na=False))


def write_csv(frame, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, encoding="utf-8", float_format="%.17g")


def clean_parameters(raw):
    obj = json.loads(raw or "{}")
    if not isinstance(obj, dict) or set(obj) - PARAMETER_KEYS:
        raise ValueError("Unexpected transformation parameter schema")
    def valid(value):
        if isinstance(value, str):
            return value == "minimum_image_dimension"
        if isinstance(value, list):
            return all(valid(item) for item in value)
        return isinstance(value, (int, float)) and np.isfinite(value)
    if not all(valid(value) for value in obj.values()):
        raise ValueError("Unexpected transformation parameter content")
    return obj


def export(root, output, image_archives=None, statistics=None, real_experiment_seed=None, synthetic_experiment_seed=None):
    root, output = Path(root).resolve(), Path(output).resolve()
    if root == output or root in output.parents:
        raise ValueError("Keep publication output outside private experiment storage")
    frames = {folder: read_csv(root / folder / "gt.csv") for folder in DATASETS}
    identities, origins, metadata, image_paths = {}, {}, [], {}
    for folder in ["original", "sintetico"]:
        frame = frames[folder]
        if frame.filename.duplicated().any():
            raise ValueError("Duplicate original filenames")
        prefix = "R" if folder == "original" else "S"
        for index, name in enumerate(sorted(frame.filename), 1):
            identities[(folder, name)] = prefix + f"{index:04d}"
            origins[(folder, name)] = prefix + f"{index:04d}"
    for folder, original in [("aumentada", "original"), ("sintetico_aum", "sintetico")]:
        frame = frames[folder]
        for row in frame.itertuples(index=False):
            origin = identities[(original, row.original_filename)]
            if row.transformation not in {"T01", "T02", "T03", "T04", "T05", "T06", "T08"} or row.severity not in {"mild", "moderate", "severe"}:
                raise ValueError("Unexpected research transformation or severity")
            identity = f"{origin}_{row.transformation}_{row.severity}"
            identities[(folder, row.filename)] = identity
            origins[(folder, row.filename)] = origin
        if len({identities[(folder, n)] for n in frame.filename}) != len(frame):
            raise ValueError("Duplicate public image identifiers")
    truth_rows = []
    for folder, dataset in DATASETS.items():
        synthetic = folder.startswith("sintetico")
        frame = frames[folder]
        if "source_type" in frame:
            expected = "synthetic_augmented" if folder == "sintetico_aum" else "synthetic" if synthetic else "augmented"
            if folder != "original" and not frame.source_type.eq(expected).all():
                raise ValueError("Unexpected source type")
        for row in frame.to_dict("records"):
            name = row["filename"]
            identity, origin = identities[(folder, name)], origins[(folder, name)]
            path = root / folder / "ci" / name
            with Image.open(path) as image:
                width, height = image.size
            public = {"dataset": dataset, "image_id": identity, "origin_id": origin,
                      "transformation": row.get("transformation") or "original",
                      "severity": row.get("severity") or "none", "width": width, "height": height,
                      "seed": "", "seed_status": "not_recovered",
                      "transformation_parameters": json.dumps(clean_parameters(row.get("transformation_parameters", "{}")), sort_keys=True)}
            if folder == "aumentada" and real_experiment_seed is not None:
                public["experiment_seed"] = real_experiment_seed
                public["experiment_seed_source"] = "user_provided_configuration"
            if synthetic and synthetic_experiment_seed is not None:
                public["experiment_seed"] = synthetic_experiment_seed
                public["experiment_seed_source"] = "user_confirmation"
            if synthetic:
                public["filename"] = identity + ".png"
                public["original_filename"] = origin + ".png"
                public["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
                truth_rows.append({"dataset": dataset, "filename": identity + ".png",
                                   "image_id": identity, "origin_id": origin, **{f: row[f] for f in FIELDS}})
                image_paths[(dataset, identity + ".png")] = path
            metadata.append(public)
    meta = pd.DataFrame(metadata)
    for dataset, part in meta.groupby("dataset", sort=True):
        # Real metadata never includes source filenames, UUIDs, hashes, or text.
        if "experiment_seed" not in part or part.experiment_seed.isna().all():
            part = part.drop(columns=["experiment_seed", "experiment_seed_source"], errors="ignore")
        if "experiment_seed" in part:
            part["experiment_seed"] = part.experiment_seed.astype("Int64")
        if dataset.startswith("real"):
            part = part.drop(columns=["filename", "original_filename", "sha256"], errors="ignore")
        write_csv(part, output / "datasets" / (dataset + "_metadata.csv"))
    truths = pd.DataFrame(truth_rows)
    for dataset, part in truths.groupby("dataset", sort=True):
        write_csv(part, output / "datasets" / (dataset + "_ground_truth.csv"))
    all_details, all_benchmarks, coverage = [], [], []
    for folder, dataset in DATASETS.items():
        gt = frames[folder]
        for model, label in MODELS.items():
            location = root / folder / "resultado" / model
            detail = read_csv(location / "metricas_ned_detalle.csv")
            if detail.filename.duplicated().any() or set(detail.filename) != set(gt.filename):
                raise ValueError("Metric identifiers do not match ground truth")
            values = detail[METRICS].apply(pd.to_numeric, errors="raise")
            if not np.isfinite(values.to_numpy()).all():
                raise ValueError("Nonfinite metric values")
            if not values[NED + FIELDS].ge(0).all().all() or not values[NED + FIELDS].le(1).all().all():
                raise ValueError("Invalid NED range")
            if not values[EMA + ["EMA_"+f for f in FIELDS]].ge(0).all().all() or not values[EMA + ["EMA_"+f for f in FIELDS]].le(100).all().all():
                raise ValueError("Invalid EMA range")
            if not (values[["EMA_"+f for f in FIELDS]].to_numpy() == values[FIELDS].eq(0).to_numpy()*100).all():
                raise ValueError("Field EMA disagrees with NED")
            ids = detail.filename.map(lambda n: identities[(folder, n)])
            safe = pd.DataFrame({"dataset": dataset, "model": label, "image_id": ids})
            safe = safe.merge(meta.loc[meta.dataset.eq(dataset), ["image_id", "origin_id", "transformation", "severity"]], on="image_id", validate="one_to_one", sort=False)
            # Merge values by public identifier; never rely on metadata row order.
            mapped = values.copy(); mapped["image_id"] = ids
            safe = safe.merge(mapped, on="image_id", validate="one_to_one")
            all_details.append(safe)
            candidates = sorted(location.glob("ocr_benchmark_*.xlsx"))
            if not candidates:
                raise ValueError("Missing benchmark source")
            book = pd.ExcelFile(candidates[-1])
            benchmark = english_columns(pd.read_excel(book, sheet_name="Resultados", dtype=str).fillna(""))
            if benchmark.filename.duplicated().any() or set(benchmark.filename) != set(gt.filename):
                raise ValueError("Benchmark population does not match ground truth")
            timings = benchmark[TIMING].apply(pd.to_numeric, errors="coerce")
            valid = np.isfinite(timings.to_numpy()).all(axis=1) & timings.ge(0).all(axis=1)
            if "error" in benchmark: valid &= benchmark.error.eq("")
            records = pd.DataFrame({"dataset": dataset, "model": label,
                                    "image_id": benchmark.filename.map(lambda n: identities[(folder, n)]),
                                    "valid": valid})
            for col in TIMING: records[col] = timings[col]
            records = records.merge(meta.loc[meta.dataset.eq(dataset), ["image_id", "origin_id", "transformation", "severity"]], on="image_id", validate="one_to_one")
            all_benchmarks.append(records)
            coverage.append({"dataset": dataset, "model": label, "expected_images": len(gt),
                             "metric_images": len(safe), "valid_benchmark_images": int(valid.sum()),
                             "checkpoint_revision": "not_recorded", "hugging_face_id": MODEL_IDS[label], "model_version_source": REGISTRY["version_source"]})
    details = pd.concat(all_details, ignore_index=True)
    benchmarks = pd.concat(all_benchmarks, ignore_index=True)
    write_csv(details, output / "results/per_image_metrics.csv")
    write_csv(benchmarks, output / "results/per_image_benchmarks.csv")
    write_csv(pd.DataFrame(coverage), output / "results/coverage.csv")
    expanded = [details]
    for prefix in ["real", "synthetic"]:
        part = details.loc[details.dataset.str.startswith(prefix)].copy()
        part["dataset"] = prefix + "_combined"; expanded.append(part)
    combined = pd.concat(expanded, ignore_index=True)
    rows = []
    for (dataset, model), part in combined.groupby(["dataset", "model"]):
        row = {"dataset": dataset, "model": model, "n_images": len(part), "n_origins": part.origin_id.nunique()}
        row.update({col: part[col].mean() for col in METRICS}); rows.append(row)
    write_csv(pd.DataFrame(rows), output / "summaries/by_dataset.csv")
    rows = []
    for keys, part in details.groupby(["dataset", "model", "transformation", "severity"]):
        row = dict(zip(["dataset", "model", "transformation", "severity"], keys))
        row.update(n_images=len(part), n_origins=part.origin_id.nunique())
        row.update({col: part[col].mean() for col in METRICS})
        perf = benchmarks.loc[benchmarks.dataset.eq(keys[0]) & benchmarks.model.eq(keys[1]) & benchmarks.transformation.eq(keys[2]) & benchmarks.severity.eq(keys[3]) & benchmarks.valid]
        row.update(valid_benchmark_images=len(perf), inference_time_mean_s=perf.inference_time_s.mean(), gpu_peak_mean_mib=perf.gpu_inference_peak_mb.mean())
        rows.append(row)
    write_csv(pd.DataFrame(rows), output / "summaries/by_transformation.csv")
    rows = []
    for (dataset, model), part in combined.groupby(["dataset", "model"]):
        for field in FIELDS:
            rows.append({"dataset": dataset, "model": model, "field": field, "images": len(part),
                         "mean_ned": part[field].mean(), "correct": int(part["EMA_"+field].eq(100).sum()),
                         "ema_pct": part["EMA_"+field].mean()})
    write_csv(pd.DataFrame(rows), output / "summaries/by_field.csv")
    settings = meta.loc[meta.transformation.ne("original"), ["dataset", "transformation", "severity", "transformation_parameters"]].drop_duplicates()
    write_csv(settings, output / "datasets/transformation_settings.csv")
    if statistics:
        source = Path(statistics)
        for name in ["descriptive_statistics.csv", "bootstrap_confidence_intervals.csv", "friedman_results.csv", "wilcoxon_holm_results.csv"]:
            table = canonical_model_columns(pd.read_csv(source / name, float_precision="round_trip"))
            # Free-text notes are unnecessary for numerical reproduction and may contain paths.
            table = table.drop(columns=["note"], errors="ignore")
            text_cols = table[[col for col in table if pd.api.types.is_string_dtype(table[col])]]
            for col in text_cols:
                if table[col].fillna("").astype(str).str.contains(r"[/\\]|@|[0-9a-f]{8}-[0-9a-f]{4}", regex=True).any():
                    raise ValueError("Review statistical text before publication")
            write_csv(table, output / "statistics" / name)
        from statistical_analysis import adjust_existing_tables
        adjust_existing_tables(output / "statistics", output / "statistics")
    if image_archives:
        archives = Path(image_archives); archives.mkdir(parents=True, exist_ok=True)
        for dataset in ["synthetic_original", "synthetic_augmented"]:
            with zipfile.ZipFile(archives / (dataset+"_images.zip"), "w", compression=zipfile.ZIP_STORED) as archive:
                for (kind, filename), path in sorted(image_paths.items()):
                    if kind == dataset: archive.write(path, "images/"+filename)
    manifest = {"version": 1, "synthetic_original_images": len(frames["sintetico"]), "synthetic_augmented_images": len(frames["sintetico_aum"]),
                "real_original_metric_images_per_model": len(frames["original"]), "real_augmented_metric_images_per_model": len(frames["aumentada"]),
                "models": list(MODELS.values()), "metric_rows": len(details), "benchmark_rows": len(benchmarks),
                "generation_seeds": "per_image_seeds_not_recovered",
                "confirmed_experiment_seeds": ({"real_augmented": real_experiment_seed} if real_experiment_seed is not None else {}) | ({"synthetic_original": synthetic_experiment_seed, "synthetic_augmented": synthetic_experiment_seed} if synthetic_experiment_seed is not None else {}),
                "checkpoint_revisions": "weight_commit_revisions_not_recorded", "model_registry": "model_registry.json", "model_version_source": REGISTRY["version_source"], "hugging_face_ids": MODEL_IDS,
                "real_data_policy": "Numerical metrics and geometry only; no images, ground truth, OCR, source names, UUIDs, image hashes, paths, or error messages.",
                "statistical_tables": "Existing raw test statistics with primary Holm families refreshed; descriptive statistics and bootstrap intervals are not recalculated." if statistics else "not_exported"}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"metric_rows": len(details), "benchmark_rows": len(benchmarks), "metadata_rows": len(meta), "synthetic_ground_truth_rows": len(truths)}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiments", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--image-archives", type=Path)
    parser.add_argument("--statistics", type=Path)
    parser.add_argument("--real-experiment-seed", type=int, help="User-confirmed base seed; does not establish per-image seeds")
    parser.add_argument("--synthetic-experiment-seed", type=int, help="User-confirmed synthetic base seed; does not establish per-image seeds")
    args = parser.parse_args()
    if args.real_experiment_seed is not None and not 0 <= args.real_experiment_seed < 2**32:
        parser.error("Base seed must be an unsigned 32-bit integer")
    if args.synthetic_experiment_seed is not None and not 0 <= args.synthetic_experiment_seed < 2**32:
        parser.error("Synthetic base seed must be an unsigned 32-bit integer")
    export(args.experiments, args.output, args.image_archives, args.statistics, args.real_experiment_seed, args.synthetic_experiment_seed)


if __name__ == "__main__":
    main()
