"""Generate publication figures from existing public origin-level OCR statistics."""
import argparse
import hashlib
import json
import platform
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MODEL_REGISTRY = json.loads((ROOT/"model_registry.json").read_text(encoding="utf-8"))
MODELS = [entry["display_name"] for entry in MODEL_REGISTRY["models"]]
COLORS = dict(zip(MODELS, ["#0072B2", "#D55E00", "#009E73"]))
MARKERS = ["o", "s", "^"]
COLUMNS = {"NED": {"Overall": "ned_overall", "Text": "ned_text", "Dates": "ned_dates", "ID": "ned_id"},
           "EMA": {"Overall": "EMA_overall", "Text": "EMA_text", "Dates": "EMA_dates", "ID": "EMA_id"}}
BASE = {"real_original": ("Real original", 50, 50, 1), "real_augmented": ("Real augmented", 350, 50, 7),
        "synthetic_original": ("Synthetic original", 100, 100, 1), "synthetic_augmented": ("Synthetic augmented", 700, 100, 7)}
SOURCES = {"metrics": "results/per_image_metrics.csv", "descriptions": "statistics/descriptive_statistics.csv",
           "intervals": "statistics/bootstrap_confidence_intervals.csv", "consolidated": "summaries/by_dataset.csv"}
KEYS = ["subset", "metric", "category", "level", "model"]
TRANSFORMS = {"T01", "T02", "T03", "T04", "T05", "T06", "T08"}
ATOL, RTOL = 1e-10, 1e-9
WIDTH_MM, HEIGHT_MM, DPI = 180, 130, 600


class ValidationError(ValueError):
    """An input does not support the requested statistical representation."""


def require(condition, message):
    if not bool(condition): raise ValidationError(message)


def close(actual, expected, context):
    require(np.isclose(actual, expected, atol=ATOL, rtol=RTOL),
            f"{context}: observed {actual!r}, existing {expected!r}")
    return abs(float(actual) - float(expected))


def check_numeric(frame, columns, context):
    require(set(columns).issubset(frame), f"{context}: missing columns {sorted(set(columns)-set(frame))}")
    for col in columns:
        try: frame[col] = pd.to_numeric(frame[col], errors="raise")
        except (TypeError, ValueError): raise ValidationError(f"{context}: nonnumeric {col}") from None
    require(np.isfinite(frame[columns].to_numpy(dtype=float)).all(), f"{context}: missing or nonfinite values")


def load_inputs(artifacts):
    tables = {}
    for key, relative in SOURCES.items():
        path = Path(artifacts) / relative
        require(path.is_file(), f"Missing required input: {relative}")
        tables[key] = pd.read_csv(path, float_precision="round_trip")
        aliases = {entry["legacy_label"]: entry["display_name"] for entry in MODEL_REGISTRY["models"]}
        if "model" in tables[key]: tables[key]["model"] = tables[key].model.replace(aliases)
    return tables


def validate_and_prepare(tables):
    metrics, descriptions, intervals, consolidated = [tables[key].copy() for key in SOURCES]
    columns = [c for group in COLUMNS.values() for c in group.values()]
    required = {"dataset", "model", "image_id", "origin_id", "transformation"}
    require(required.issubset(metrics), "Per-image table is missing identifiers or transformation codes")
    require(set(metrics.dataset) == set(BASE), "Per-image input must contain exactly the four base datasets; Combined rows would duplicate images")
    require(set(metrics.model) == set(MODELS), "Unexpected or missing confirmed model labels")
    require(not metrics.duplicated(["dataset", "model", "image_id"]).any(), "Duplicate per-image observations")
    check_numeric(metrics, columns, "Per-image metrics")
    for metric, mapping in COLUMNS.items():
        values = metrics[list(mapping.values())]
        require(values.ge(0).all().all() and values.le(1 if metric == "NED" else 100).all().all(), f"{metric}: values outside permitted range")
    subsets, samples = {}, []
    for dataset, (subset, n_images, n_origins, group_size) in BASE.items():
        frame = metrics.loc[metrics.dataset.eq(dataset)].copy()
        reference = None
        for model in MODELS:
            part = frame.loc[frame.model.eq(model)]
            require(len(part) == n_images, f"{subset}/{model}: expected {n_images} images, found {len(part)}")
            require(part.origin_id.nunique() == n_origins, f"{subset}/{model}: unexpected origin count")
            require(part.groupby("origin_id").size().eq(group_size).all(), f"{subset}/{model}: unexpected images per origin")
            prefix = "R" if dataset.startswith("real") else "S"
            require(part.origin_id.astype(str).str.fullmatch(prefix+r"[0-9]{4}").all(), f"{subset}: source identifiers must use public pseudonyms")
            paired = part[["image_id", "origin_id", "transformation"]].sort_values("image_id").reset_index(drop=True)
            if reference is None: reference = paired
            else: require(reference.equals(paired), f"{subset}: models have different image/origin/transform pairings")
            if group_size == 7:
                require(part.groupby("origin_id").transformation.apply(lambda x: set(x) == TRANSFORMS and len(x) == 7).all(), f"{subset}: each origin must contain all seven distinct variants")
            else:
                require(part.image_id.eq(part.origin_id).all() and part.transformation.eq("original").all(), f"{subset}: original image must identify its own origin")
        subsets[subset] = frame
    for prefix in ["real", "synthetic"]:
        first, second = subsets[prefix.title()+" original"], subsets[prefix.title()+" augmented"]
        require(set(first.origin_id) == set(second.origin_id), f"{prefix}: original and augmented origins differ")
        combined = pd.concat([first, second], ignore_index=True)
        require(not combined.duplicated(["model", "image_id"]).any(), f"{prefix}: duplicate Combined image")
        require(combined.groupby(["model", "origin_id"]).size().eq(8).all(), f"{prefix}: Combined must have eight images per origin")
        subsets[prefix.title()+" combined"] = combined
    expected_keys = {(subset, metric, category, "origin", model) for subset in subsets for metric in COLUMNS for category in COLUMNS[metric] for model in MODELS}
    for name, table in [("descriptions", descriptions), ("intervals", intervals)]:
        require(set(KEYS).issubset(table), f"{name}: missing selection keys")
        table = table.loc[table.level.eq("origin")].copy()
        require(not table.duplicated(KEYS).any(), f"{name}: duplicate origin-level statistics")
        require(set(table[KEYS].itertuples(index=False, name=None)) == expected_keys, f"{name}: missing or unexpected subset/model/metric/category combinations")
        if name == "descriptions": descriptions = table
        else: intervals = table
    desc_cols = ["mean", "sd", "median", "q1", "q3", "min", "max", "ci95_low", "ci95_high", "n_images", "n_units", "n_observations"]
    ci_cols = ["mean", "ci95_low", "ci95_high", "n_images", "n_units", "iterations", "seed"]
    check_numeric(descriptions, desc_cols, "Origin-level descriptions")
    check_numeric(intervals, ci_cols, "Existing confidence intervals")
    require(intervals.method.eq("cluster percentile bootstrap").all(), "Unexpected interval method")
    descriptions = descriptions.set_index(KEYS)
    intervals = intervals.set_index(KEYS)
    require(not consolidated.duplicated(["dataset", "model"]).any(), "Duplicate consolidated rows")
    check_numeric(consolidated, columns, "Consolidated means")
    consolidated = consolidated.set_index(["dataset", "model"])
    overall, categories, box_stats, source_rows = [], [], [], []
    max_difference, checks = 0.0, 0
    for subset, frame in subsets.items():
        dataset = subset.lower().replace(" ", "_")
        for model in MODELS:
            part = frame.loc[frame.model.eq(model)]
            grouped = part.groupby("origin_id", sort=True)[columns].mean()
            counts = part.groupby("origin_id").size()
            samples.append({"subset": subset, "model": model, "n_images": len(part), "n_origins": len(grouped), "images_per_origin": int(counts.iloc[0])})
            if subset.endswith("combined"):
                for origin, row in grouped.iterrows():
                    source_rows.append({"subset": subset, "model": model, "origin_id": origin, "level": "origin", "n_images": int(counts.loc[origin]), "ned_overall": row.ned_overall, "EMA_overall": row.EMA_overall})
            for metric, mapping in COLUMNS.items():
                for category, column in mapping.items():
                    key = (subset, metric, category, "origin", model)
                    row, ci = descriptions.loc[key], intervals.loc[key]
                    require(row.analysis == ("primary" if category == "Overall" else "secondary"), f"{key}: unexpected analysis classification")
                    values = grouped[column].to_numpy()
                    observed = {"mean": values.mean(), "sd": values.std(ddof=1), "median": np.quantile(values, .5), "q1": np.quantile(values, .25), "q3": np.quantile(values, .75), "min": values.min(), "max": values.max()}
                    for name, value in observed.items():
                        max_difference = max(max_difference, close(value, row[name], f"{key}/{name}")); checks += 1
                    for field in ["mean", "ci95_low", "ci95_high"]:
                        max_difference = max(max_difference, close(ci[field], row[field], f"{key}/CI/{field}")); checks += 1
                    for record in [row, ci]:
                        require(record.n_images == len(part) and record.n_units == len(values), f"{key}: sample counts disagree")
                    require(row.n_observations == len(values), f"{key}: observation count is not the origin count")
                    limit = 1 if metric == "NED" else 100
                    require(0 <= ci.ci95_low <= ci['mean'] <= ci.ci95_high <= limit, f"{key}: invalid interval limits")
                    try: consolidated_mean = consolidated.loc[(dataset, model), column]
                    except KeyError: raise ValidationError(f"{dataset}/{model}: consolidated mean missing") from None
                    max_difference = max(max_difference, close(values.mean(), consolidated_mean, f"{key}/consolidated")); checks += 1
                    metadata = {"subset": subset, "model": model, "metric": metric, "category": category, "level": "origin", "n_images": len(part), "n_units": len(values), "n_observations": len(values)}
                    if category == "Overall":
                        overall.append({**metadata, "mean": ci['mean'], "ci95_low": ci.ci95_low, "ci95_high": ci.ci95_high, "bootstrap_iterations": int(ci.iterations), "bootstrap_seed": int(ci.seed), "method": ci.method})
                        if subset.endswith("combined"):
                            box_stats.append({**metadata, **{k: row[k] for k in ["mean", "median", "q1", "q3", "min", "max"]}, "images_per_origin": 8})
                    elif subset.endswith("combined"):
                        categories.append({**metadata, "mean": row['mean']})
    data = {"overall_recognition_ci": pd.DataFrame(overall), "source_level_recognition": pd.DataFrame(source_rows), "source_level_boxplot_statistics": pd.DataFrame(box_stats), "category_recognition": pd.DataFrame(categories)}
    report = {"passed": True, "numeric_comparisons": checks, "max_absolute_difference": max_difference, "absolute_tolerance": ATOL, "relative_tolerance": RTOL, "sample_counts": samples, "bootstrap_recalculated": False, "recognition_metrics_recalculated": False}
    return data, report


def choose_font():
    for family in ["Times New Roman", "DejaVu Serif"]:
        try:
            path = font_manager.findfont(font_manager.FontProperties(family=family), fallback_to_default=False)
            return {"family": family, "filename": Path(path).name}
        except ValueError: pass
    raise RuntimeError("No suitable serif font is available")


def style():
    font = choose_font()
    plt.rcParams.update({"font.family": font["family"], "font.size": 9, "axes.titlesize": 10,
                         "axes.labelsize": 9, "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
                         "legend.fontsize": 9, "figure.facecolor": "white", "axes.facecolor": "white",
                         "savefig.facecolor": "white", "pdf.fonttype": 42, "ps.fonttype": 42,
                         "svg.fonttype": "none", "svg.hashsalt": "ocr-publication-figures"})
    return font


def canvas():
    figure, axes = plt.subplots(2, 2, figsize=(WIDTH_MM/25.4, HEIGHT_MM/25.4))
    figure.subplots_adjust(left=.105, right=.985, bottom=.105, top=.87, hspace=.53, wspace=.30)
    handles = [Line2D([], [], color=COLORS[model], marker=MARKERS[index], label=model, linewidth=1.2, markersize=4) for index, model in enumerate(MODELS)]
    figure.legend(handles=handles, loc="upper center", bbox_to_anchor=(.5, .985), ncol=3, frameon=False, columnspacing=1.8)
    for axis in axes.flat:
        axis.spines[["top", "right"]].set_visible(False)
        axis.tick_params(width=.6, length=3)
        axis.yaxis.set_major_locator(MaxNLocator(nbins=5))
    return figure, axes


def bounds(values, metric):
    if metric == "EMA": return (0, 100)
    highest = float(np.max(values))
    return (0, min(1, max(.05, highest*1.12)))


def save(figure, output, name):
    metadata = {"png": {"Software": "ocr-evaluation publication_figures"}, "pdf": {"Creator": "ocr-evaluation publication_figures", "CreationDate": None, "ModDate": None}, "svg": {"Date": None}}
    for extension in ["png", "pdf", "svg"]:
        figure.savefig(output/(name+"."+extension), dpi=DPI, facecolor="white", edgecolor="white", transparent=False, metadata=metadata[extension])
        if extension == "svg":
            path = output/(name+".svg")
            path.write_text("\n".join(line.rstrip() for line in path.read_text(encoding="utf-8").splitlines())+"\n", encoding="utf-8")
    plt.close(figure)


def plot_overall(table, output):
    figure, axes = canvas()
    for index, (prefix, metric) in enumerate([("Real", "NED"), ("Synthetic", "NED"), ("Real", "EMA"), ("Synthetic", "EMA")]):
        axis = axes.flat[index]
        labels = ["Original", "Augmented", "Combined"]
        for number, model in enumerate(MODELS):
            part = table.loc[table.model.eq(model)&table.metric.eq(metric)].set_index("subset").loc[[prefix+" "+x.lower() for x in labels]]
            values = part['mean'].to_numpy()
            errors = np.vstack([values-part.ci95_low, part.ci95_high-values])
            axis.errorbar(np.arange(3)+(number-1)*.16, values, yerr=errors, fmt=MARKERS[number], color=COLORS[model], markersize=4, capsize=2.5, linewidth=1, linestyle="none")
        axis.set_xticks(range(3), labels)
        axis.set_xlim(-.45, 2.45)
        axis.set_ylim(*bounds(table.loc[table.metric.eq(metric), "ci95_high"], metric))
        axis.set_ylabel("Mean NED" if metric == "NED" else "Mean EMA (%)")
        axis.set_title(f"({chr(97+index)}) {prefix} dataset - {metric}", loc="left", pad=7)
    save(figure, output, "figure_03_overall_recognition")


def plot_distributions(table, output):
    figure, axes = canvas()
    for index, (prefix, metric) in enumerate([("Real", "NED"), ("Synthetic", "NED"), ("Real", "EMA"), ("Synthetic", "EMA")]):
        axis = axes.flat[index]
        part = table.loc[table.subset.eq(prefix+" combined") & table.metric.eq(metric)].set_index("model")
        statistics = [{"med": part.loc[model, "median"], "q1": part.loc[model, "q1"], "q3": part.loc[model, "q3"], "whislo": part.loc[model, "min"], "whishi": part.loc[model, "max"], "fliers": []} for model in MODELS]
        artists = axis.bxp(statistics, positions=range(3), widths=.5, patch_artist=True, showfliers=False, manage_ticks=False, medianprops={"color": "#222222", "linewidth": 1.2})
        for patch, model in zip(artists['boxes'], MODELS):
            patch.set_facecolor(COLORS[model]); patch.set_alpha(.6)
        axis.set_xticks(range(3), MODELS, fontsize=8)
        axis.set_xlim(-.5, 2.5)
        axis.set_ylim(*bounds(table.loc[table.metric.eq(metric), "max"], metric))
        axis.set_ylabel("Origin-level mean NED" if metric == "NED" else "Origin-level mean EMA (%)")
        axis.set_title(f"({chr(97+index)}) {prefix} combined - {metric}", loc="left", pad=7)
    save(figure, output, "figure_04_source_level_distributions")


def plot_categories(table, output):
    figure, axes = canvas()
    for index, (prefix, metric) in enumerate([("Real", "NED"), ("Synthetic", "NED"), ("Real", "EMA"), ("Synthetic", "EMA")]):
        axis = axes.flat[index]
        for number, model in enumerate(MODELS):
            part = table.loc[table.subset.eq(prefix+" combined") & table.metric.eq(metric) & table.model.eq(model)].set_index("category").loc[["Text", "Dates", "ID"]]
            axis.bar(np.arange(3)+(number-1)*.23, part['mean'], width=.21, color=COLORS[model], edgecolor="white", linewidth=.35)
        axis.set_xticks(range(3), ["Text", "Dates", "ID"])
        axis.set_ylim(*bounds(table.loc[table.metric.eq(metric), "mean"], metric))
        axis.set_ylabel("Mean NED" if metric == "NED" else "Mean EMA (%)")
        axis.set_title(f"({chr(97+index)}) {prefix} combined - {metric}", loc="left", pad=7)
    save(figure, output, "figure_s01_category_recognition")


def sha256(path):
    path = Path(path)
    content = path.read_bytes()
    if path.suffix.lower() in {".csv", ".py", ".svg", ".json", ".md"}:
        content = content.replace(b"\r\n", b"\n")
    return hashlib.sha256(content).hexdigest()


def relative(path):
    import os
    return Path(os.path.relpath(Path(path).resolve(), ROOT)).as_posix()


def generate(artifacts, output):
    artifacts, output = Path(artifacts).resolve(), Path(output).resolve()
    require(output != artifacts and artifacts not in output.parents and output not in artifacts.parents, "Keep figure output separate from the input artifact directory")
    output.mkdir(parents=True, exist_ok=True)
    paths = {key: artifacts/value for key, value in SOURCES.items()}
    before = {key: sha256(path) for key, path in paths.items() if path.is_file()}
    before_bytes = {key: hashlib.sha256(path.read_bytes()).hexdigest() for key, path in paths.items() if path.is_file()}
    try:
        data, validation = validate_and_prepare(load_inputs(artifacts))
    except ValidationError as error:
        (output/"validation_report.md").write_text("# Figure validation\n\nStatus: FAILED. No figures were generated in this execution.\n\n"+str(error)+"\n", encoding="utf-8")
        raise
    data_dir, figures_dir = output/"data", output/"figures"
    data_dir.mkdir(exist_ok=True); figures_dir.mkdir(exist_ok=True)
    for name, table in data.items(): table.to_csv(data_dir/(name+".csv"), index=False, float_format="%.17g", encoding="utf-8")
    font = style()
    plot_overall(data["overall_recognition_ci"], figures_dir)
    plot_distributions(data["source_level_boxplot_statistics"], figures_dir)
    plot_categories(data["category_recognition"], figures_dir)
    products = []
    for path in sorted(figures_dir.glob("figure_*.*")):
        record = {"path": path.relative_to(output).as_posix(), "sha256": sha256(path), "bytes": path.stat().st_size}
        if path.suffix == ".png":
            with Image.open(path) as image:
                record.update(width_px=image.width, height_px=image.height, dpi=list(image.info.get("dpi", [])), background=list(image.convert("RGB").getpixel((0, 0))))
                require(abs(image.width-WIDTH_MM/25.4*DPI)<=1 and abs(image.height-HEIGHT_MM/25.4*DPI)<=1, "Unexpected raster dimensions")
                require(all(abs(value-DPI)<.05 for value in record['dpi']) and len(record['dpi'])==2, "PNG must record 600 DPI")
                require(record['background']==[255,255,255], "PNG corner must have a white background")
        products.append(record)
    require(len(products)==9, "Expected exactly three figures in three formats")
    require(before == {key: sha256(path) for key, path in paths.items()}, "An input file changed during generation")
    require(before_bytes == {key: hashlib.sha256(path.read_bytes()).hexdigest() for key, path in paths.items()}, "Input bytes changed during generation")
    manifest = {"hash_convention": "SHA-256; UTF-8 text line endings normalized to LF; binary files hashed as-is", "inputs": {key: {"path": relative(path), "sha256": before[key]} for key, path in paths.items()},
                "script": {"path": "publication_figures/generate_figures.py", "sha256": sha256(__file__)},
                "versions": {"python": platform.python_version(), "matplotlib": matplotlib.__version__, "numpy": np.__version__, "pandas": pd.__version__},
                "font": font, "layout": {"width_mm": WIDTH_MM, "height_mm": HEIGHT_MM, "png_dpi": DPI, "background": "white", "pdf_fonttype": 42, "svg_text": "editable text"},
                "model_registry": {"path": "model_registry.json", "sha256": sha256(ROOT/"model_registry.json")}, "model_version_source": MODEL_REGISTRY["version_source"], "models": MODEL_REGISTRY["models"], "model_order": MODELS, "model_colors": COLORS, "statistical_level": "origin", "ci_source": SOURCES['intervals'], "boxplot_source": SOURCES['descriptions'],
                "whiskers": "minimum and maximum origin means", "csv_precision": "17 significant digits, no presentation rounding", "validation": validation, "outputs": products}
    (output/"manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    lines = ["# Figure validation", "", "Status: PASSED.", "", f"Numeric comparisons: {validation['numeric_comparisons']}.", f"Maximum absolute difference: {validation['max_absolute_difference']:.17g}.", f"Tolerances: atol={ATOL}, rtol={RTOL}.", "", "All 144 origin-level model/subset/metric/category records were checked against the per-origin observations, existing descriptions, existing confidence intervals, and consolidated means.", "", "Original/augmented/combined origin sizes are 1/7/8. Real datasets have 50 independent origins per model; synthetic datasets have 100. All models have identical image/origin/transform pairings. Combined observations were assembled only from the four base datasets.", "", "No OCR inference, recognition metric recalculation, bootstrap resampling, or new significance testing was performed. Only arithmetic means of existing numerical image metrics were calculated for validation and export.", "", "Boxplot quartiles and min/max whiskers were reused from origin-level descriptions and independently checked with linear sample quantiles. Error bars use the existing cluster bootstrap intervals, never SD or SEM.", "", "Input hashes were unchanged. Three separate complete figures were exported in PNG (600 DPI, white background), PDF, and SVG at 180 x 130 mm. Only public pseudonymous origin IDs were exported.", "", f"Font: {font['family']} ({font['filename']}).", "", "## Limitations", "", "Model release names and Hugging Face identifiers follow the author-confirmed registry. Immutable weight commit revisions were not recorded. Existing intervals and statistics are reused as recorded; no new inferential claims are made. The manifest records their provenance. SVG preserves editable text and requires the recorded font for identical rendering."]
    (output/"validation_report.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    print(json.dumps({"figures": 3, "files": 9, "data_tables": 4, "font": font['family'], "max_absolute_difference": validation['max_absolute_difference']}))
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifacts", type=Path, default=ROOT/"artifacts")
    parser.add_argument("--output", type=Path, default=ROOT/"publication_figures")
    args = parser.parse_args()
    try: generate(args.artifacts, args.output)
    except ValidationError as error: parser.exit(1, "Validation failed: "+str(error)+"\n")


if __name__ == "__main__": main()
