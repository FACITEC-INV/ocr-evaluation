"""Paired, origin-clustered analysis of existing per-image OCR metrics."""
import argparse
import hashlib
import itertools
import json
import platform
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
from scipy import stats
from legacy_schema import english_columns
import statsmodels
from statsmodels.stats.multitest import multipletests

MODELS = {"deepseek": "DeepSeek-OCR", "mineru": "MinerU2.5", "paddleocr": "PaddleOCR-VL"}
BASE = {"original": ("Real original", 50, 50), "aumentada": ("Real augmented", 350, 50),
        "sintetico": ("Synthetic original", 100, 100), "sintetico_aum": ("Synthetic augmented", 700, 100)}
CATEGORIES = ["Overall", "Text", "Dates", "ID"]
METRIC_COLUMNS = {metric: {cat: ("ned_" if metric == "NED" else "EMA_") + cat.lower()
                           for cat in CATEGORIES} for metric in ["NED", "EMA"]}
ALPHA = 0.05
ITERATIONS = 10000
SEED = 42


class InsufficientData(ValueError):
    pass


def read_csv(path):
    import csv
    with Path(path).open(encoding="utf-8-sig") as stream:
        header = stream.readline()
    try:
        sep = csv.Sniffer().sniff(header, delimiters=",;\t").delimiter
    except csv.Error:
        sep = ","
    return english_columns(pd.read_csv(path, sep=sep, encoding="utf-8-sig", dtype=str, keep_default_na=False))


def identifier(frame):
    for name in ["filename"]:
        if name in frame:
            values = frame[name].str.strip()
            if values.eq("").any() or values.duplicated().any():
                raise InsufficientData("Blank or duplicate image identifiers")
            return values
    raise InsufficientData("No filename identifier; aggregates alone cannot support paired inference")


def provenance(path):
    return {"path": str(Path(path).resolve()), "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest()}


def metadata_origin_map(root):
    """Use explicit filename-to-parent metadata, never inferred row/content matches."""
    rows, sources = [], []
    for original, augmented in [("original", "aumentada"), ("sintetico", "sintetico_aum")]:
        path = root / augmented / "gt.csv"
        if not path.is_file():
            continue
        frame = read_csv(path)
        if not {"original_filename", "parent_id"}.issubset(frame):
            continue
        pairs = frame.loc[frame.parent_id.str.strip().ne(""), ["original_filename", "parent_id"]].copy()
        pairs = pairs.apply(lambda col: col.str.strip()).drop_duplicates()
        if pairs.original_filename.eq("").any() or pairs.original_filename.duplicated().any() or pairs.parent_id.duplicated().any():
            raise InsufficientData(f"{path}: original_filename/parent_id is not a complete one-to-one relation")
        original_path = root / original / "gt.csv"
        if not original_path.is_file():
            continue
        originals = read_csv(original_path)
        names = identifier(originals)
        if set(names) != set(pairs.original_filename):
            raise InsufficientData(f"{path}: original_filename does not match original image identifiers")
        if "image_id" in originals:
            expected = dict(zip(names, originals.image_id.str.strip()))
            if any(expected[name] != parent for name,parent in pairs.itertuples(index=False,name=None)):
                raise InsufficientData(f"{path}: parent_id conflicts with original image_id")
        rows.extend({"subset": BASE[original][0], "filename": name, "origin_id": parent}
                    for name,parent in pairs.itertuples(index=False,name=None))
        sources.append(provenance(path))
    return pd.DataFrame(rows, columns=["subset", "filename", "origin_id"]), sources


def load_base(root, folder, mapping=None):
    gt_path = root / folder / "gt.csv"
    gt = read_csv(gt_path)
    if folder == "sintetico_aum":
        if "source_type" not in gt:
            raise InsufficientData("Synthetic augmented metadata lack source_type")
        gt = gt.loc[gt.source_type == "synthetic_augmented"].copy()
    names = identifier(gt)
    if folder in ["aumentada", "sintetico_aum"]:
        if "parent_id" not in gt or gt.parent_id.str.strip().eq("").any():
            raise InsufficientData("Augmented images lack parent_id; clustered inference unavailable")
        origins = gt.parent_id.str.strip()
    elif "image_id" in gt and not gt.image_id.str.strip().eq("").any():
        origins = gt.image_id.str.strip()
    else:
        origins = names.copy()
    if mapping is not None:
        overrides = mapping.loc[mapping.subset == BASE[folder][0]].set_index("filename").origin_id
        origins = pd.Series([overrides.get(name, origin) for name, origin in zip(names, origins)], index=gt.index)
    metadata = pd.DataFrame({"filename": names, "origin_id": origins})
    frames, inputs = [], [provenance(gt_path)]
    for key, label in MODELS.items():
        path = root / folder / "resultado" / key / "metricas_ned_detalle.csv"
        frame = read_csv(path)
        frame["filename"] = identifier(frame)
        if set(frame.filename) != set(names):
            raise InsufficientData(f"{label}: image set differs from metadata; no silent intersection is allowed")
        columns = [col for group in METRIC_COLUMNS.values() for col in group.values()]
        if not set(columns).issubset(frame):
            raise InsufficientData(f"{label}: per-image NED/EMA columns unavailable; aggregated results are insufficient")
        for metric, category_columns in METRIC_COLUMNS.items():
            for col in category_columns.values():
                frame[col] = pd.to_numeric(frame[col], errors="coerce")
                limit = 1 if metric == "NED" else 100
                if not (np.isfinite(frame[col]) & frame[col].between(0, limit)).all():
                    raise InsufficientData(f"{label}: missing, invalid or out-of-range {col}; no rows excluded")
        frame = frame[["filename", *columns]].merge(metadata, on="filename", validate="one_to_one")
        frame["model"] = label
        frames.append(frame)
        inputs.append(provenance(path))
    result = pd.concat(frames, ignore_index=True)
    expected_images, expected_units = BASE[folder][1:]
    if len(names) != expected_images or metadata.origin_id.nunique() != expected_units:
        raise InsufficientData(f"Expected {expected_images} images/{expected_units} origins; found {len(names)}/{metadata.origin_id.nunique()}")
    return result, inputs


def bootstrap_means(values, origins, iterations=ITERATIONS, seed=SEED):
    grouped = pd.DataFrame({"value": values, "origin": origins}).groupby("origin", sort=True).value.agg(["sum", "count", "mean"])
    rng = np.random.default_rng(seed)
    image_means, unit_means = [], []
    for start in range(0, iterations, 500):
        indices = rng.integers(0, len(grouped), size=(min(500, iterations-start), len(grouped)))
        image_means.extend((grouped["sum"].to_numpy()[indices].sum(axis=1) / grouped["count"].to_numpy()[indices].sum(axis=1)).tolist())
        unit_means.extend(grouped["mean"].to_numpy()[indices].mean(axis=1).tolist())
    return np.quantile(image_means, [.025, .975]), np.quantile(unit_means, [.025, .975])


def describe(values):
    values = np.asarray(values, dtype=float)
    q1, median, q3 = np.quantile(values, [.25, .5, .75])
    return {"n_observations": len(values), "mean": values.mean(), "sd": values.std(ddof=1) if len(values)>1 else np.nan,
            "median": median, "q1": q1, "q3": q3, "iqr": q3-q1, "min": values.min(), "max": values.max()}


def paired_tests(matrix, metric):
    n, k = matrix.shape
    friedman = {"n_units": n, "df": k-1, "statistic": np.nan, "p_value": np.nan,
                "significant": False, "kendalls_w": np.nan, "status": "ok", "note": ""}
    pairs = []
    if n < 3:
        friedman.update(status="not_testable", note="Fewer than three independent units")
        return friedman, pairs
    # If every block ties, the tie correction is undefined; do not invent a p-value.
    if np.all(np.ptp(matrix.to_numpy(), axis=1) == 0):
        friedman.update(status="not_testable", note="All three models tie within every origin; Friedman tie correction is undefined")
        return friedman, pairs
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        test = stats.friedmanchisquare(*(matrix[col].to_numpy() for col in matrix))
    if not np.isfinite(test.statistic) or not np.isfinite(test.pvalue):
        friedman.update(status="not_testable", note="Non-finite Friedman result")
        return friedman, pairs
    friedman.update(statistic=test.statistic, p_value=test.pvalue, significant=bool(test.pvalue < ALPHA),
                    kendalls_w=test.statistic/(n*(k-1)), note="; ".join(str(w.message) for w in caught))
    if not friedman["significant"]:
        return friedman, pairs
    for a,b in itertools.combinations(matrix.columns, 2):
        # Round only paired differences, never the stored descriptive metrics, to stabilize floating-point ties.
        difference = np.round(matrix[a].to_numpy()-matrix[b].to_numpy(), 12)
        nonzero = difference[difference != 0]
        row = {"model_a": a, "model_b": b, "n_units": n, "n_nonzero": len(nonzero), "n_zero": n-len(nonzero),
               "mean_difference_a_minus_b": (matrix[a]-matrix[b]).mean(),
               "median_difference_a_minus_b": (matrix[a]-matrix[b]).median(), "statistic": 0.0, "p_value": 1.0,
               "rank_biserial": 0.0, "status": "all_zero", "note": "All paired differences are zero"}
        if len(nonzero):
            ranks = stats.rankdata(np.abs(nonzero), method="average")
            row["rank_biserial"] = (ranks[nonzero>0].sum()-ranks[nonzero<0].sum())/ranks.sum()
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                test = stats.wilcoxon(difference, alternative="two-sided", zero_method="wilcox", correction=False, method="approx")
            row.update(statistic=test.statistic, p_value=test.pvalue, status="ok", note="; ".join(str(w.message) for w in caught))
        delta = row["mean_difference_a_minus_b"]
        row["direction"] = "equal mean" if delta == 0 else ((a if (delta<0 if metric=="NED" else delta>0) else b) + " has better mean")
        pairs.append(row)
    reject, adjusted, _, _ = multipletests([r["p_value"] for r in pairs], alpha=ALPHA, method="holm")
    for row,p,rejected in zip(pairs,adjusted,reject):
        row.update(p_holm=p, significant=bool(rejected))
    return friedman, pairs


def markdown_table(frame):
    if frame.empty:
        return "No testable results."
    def fmt(value):
        if isinstance(value, (float, np.floating)):
            return "NA" if not np.isfinite(value) else f"{value:.6g}"
        return str(value).replace("|", "/").replace("\n", " ")
    lines = ["| " + " | ".join(frame.columns) + " |", "| " + " | ".join(["---"]*len(frame.columns)) + " |"]
    lines += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in frame.itertuples(index=False, name=None)]
    return "\n".join(lines)


def run(root, output, run_id, confirmed=False, origin_map=None):
    if not confirmed:
        raise ValueError("Confirm that all input metric files belong to the new execution using --confirm-new-run")
    root, output = Path(root).resolve(), Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    subsets, inputs, issues = {}, [], []
    mapping, metadata_sources = metadata_origin_map(root)
    inputs.extend(metadata_sources)
    if origin_map:
        explicit = read_csv(origin_map)
        mapping = pd.concat([mapping, explicit], ignore_index=True).drop_duplicates()
        if not {"subset", "filename", "origin_id"}.issubset(mapping) or mapping.duplicated(["subset", "filename"]).any() or mapping.origin_id.eq("").any():
            raise ValueError("Origin map must have unique subset/filename and nonempty origin_id")
        inputs.append(provenance(origin_map))
    for folder,(name,_,_) in BASE.items():
        try:
            frame, sources = load_base(root, folder, mapping)
            subsets[name] = frame
            inputs.extend(sources)
        except (InsufficientData, OSError, ValueError) as error:
            issues.append({"subset": name, "reason": str(error)})
    for original,augmented,name,n_images,n_units in [
        ("Real original", "Real augmented", "Real combined", 400, 50),
        ("Synthetic original", "Synthetic augmented", "Synthetic combined", 800, 100)]:
        if original not in subsets or augmented not in subsets:
            issues.append({"subset": name, "reason": "One or both constituent subsets unavailable"})
            continue
        a,b = subsets[original],subsets[augmented]
        if set(a.origin_id) != set(b.origin_id):
            issues.append({"subset": name, "reason": "Original IDs cannot be linked to augmented parent_id; provide original_filename metadata or --origin-map. No inferred linkage from row order or recognized content."})
            continue
        combined = pd.concat([a,b],ignore_index=True)
        if combined.duplicated(["model","filename"]).any() or combined.filename.nunique()!=n_images or combined.origin_id.nunique()!=n_units:
            issues.append({"subset":name,"reason":"Combined image/origin counts or duplicate identifiers invalid"})
            continue
        subsets[name] = combined
    descriptions, intervals, friedmans, wilcoxons = [],[],[],[]
    for subset,frame in subsets.items():
        for metric,columns in METRIC_COLUMNS.items():
            for category,column in columns.items():
                tags = {"subset":subset,"metric":metric,"category":category,"analysis": "primary" if category=="Overall" else "secondary"}
                grouped = frame.groupby(["origin_id","model"])[column].mean().unstack("model").reindex(columns=list(MODELS.values()))
                if grouped.isna().any().any():
                    raise InsufficientData(f"{subset}: incomplete model pairing by origin")
                for model in MODELS.values():
                    image = frame.loc[frame.model==model]
                    values = image[column].to_numpy()
                    image_ci, unit_ci = bootstrap_means(values,image.origin_id.to_numpy())
                    for level,array,ci in [("image",values,image_ci),("origin",grouped[model].to_numpy(),unit_ci)]:
                        metadata = {**tags,"model":model,"level":level,"n_images":len(image),"n_units":len(grouped)}
                        descriptions.append({**metadata,**describe(array),"ci95_low":ci[0],"ci95_high":ci[1]})
                        intervals.append({**metadata,"mean":np.mean(array),"ci95_low":ci[0],"ci95_high":ci[1],"iterations":ITERATIONS,"seed":SEED,"method":"cluster percentile bootstrap"})
                friedman,pairs = paired_tests(grouped,metric)
                friedmans.append({**tags,**friedman})
                wilcoxons.extend({**tags,**pair} for pair in pairs)
    for issue in issues:
        for metric in METRIC_COLUMNS:
            for category in CATEGORIES:
                friedmans.append({"subset":issue["subset"],"metric":metric,"category":category,"analysis":"primary" if category=="Overall" else "secondary","status":"insufficient_data","note":issue["reason"]})
    tables = {"Descriptive Statistics":pd.DataFrame(descriptions),"Confidence Intervals":pd.DataFrame(intervals),
              "Friedman Test":pd.DataFrame(friedmans),"Wilcoxon-Holm Test":pd.DataFrame(wilcoxons)}
    files = ["descriptive_statistics.csv","bootstrap_confidence_intervals.csv","friedman_results.csv","wilcoxon_holm_results.csv"]
    # Stable columns even if no post-hoc test was performed.
    if tables["Wilcoxon-Holm Test"].empty:
        tables["Wilcoxon-Holm Test"] = pd.DataFrame(columns=["subset","metric","category","analysis","model_a","model_b","n_units","statistic","p_value","p_holm","significant","rank_biserial","mean_difference_a_minus_b","median_difference_a_minus_b","direction","status","note"])
    with pd.ExcelWriter(output/"statistical_analysis.xlsx",engine="openpyxl") as writer:
        for (sheet,table),filename in zip(tables.items(),files):
            table.to_csv(output/filename,index=False,encoding="utf-8-sig")
            table.to_excel(writer,sheet_name=sheet,index=False)
    report = ["# Statistical analysis of OCR performance", f"Execution: {run_id}. Input provenance was confirmed by the operator; model checkpoint revisions are not inferred from directory labels.",
        "## Methods", "Previously computed per-image NED and EMA were read directly; neither metric was recalculated. Only identifiers and parent links were read from ground-truth metadata. Exact image sets and all metric values were validated across models; no silent complete-case selection was used.",
        "Each augmented image was linked to its parent. Explicit original_filename/parent_id metadata links original filenames to parent UUIDs when available; one-to-one correspondence and coverage are validated. For augmented and combined subsets, arithmetic means within each origin were the paired observations. Original images each formed one independent unit. Image-level descriptives summarize all images; origin-level descriptives summarize within-origin means. SD uses ddof=1; quartiles use linear interpolation.",
        "Mean confidence intervals are 95% percentile cluster bootstrap intervals (10,000 resamples, numpy default_rng seed 42, origins sampled with replacement). Entire clusters were retained. Image-level means weight sampled clusters by their image counts; origin-level means weight origins equally. The RNG is reset for each model/metric/category, using common resampling when origin order agrees.",
        "Friedman tests compare three paired models at alpha=0.05; df=2. Kendall's W=chi-square/[n*(k-1)]. Overall is primary; Text, Dates and ID are secondary exploratory analyses. No correction across metrics, subsets or categories is applied.",
        "Only significant Friedman analyses trigger three two-sided paired Wilcoxon tests. Zero differences are excluded from ranking (zero_method=wilcox); average ranks handle ties. The normal approximation (method=approx, no continuity correction) is used consistently, including tied/zero data. Differences are rounded to 12 decimals solely for test ranks to avoid floating-point artificial ties. Holm adjustment covers exactly the three pairs within each metric/category/subset, not a larger family.",
        "Matched-pairs rank-biserial correlation is (positive rank sum-negative rank sum)/total nonzero rank sum for A minus B. Positive effects favor B for NED and A for EMA. All-zero pairwise differences receive W=0, p=1 and effect=0 by explicit convention. Friedman analyses with all models tied in every origin are not testable because tie correction is undefined. Constant paired effects are retained when ranking is defined. Bootstrap intervals with no variability collapse to a point.",
        "## Data limitations", markdown_table(pd.DataFrame(issues)) if issues else "All six subsets passed image and origin-link validation.", "## Primary interpretation"]
    for row in friedmans:
        if row["category"]!="Overall":continue
        if row.get("status")!="ok":
            report.append(f"{row['subset']}, {row['metric']}: inference unavailable ({row.get('note','')}).")
        else:
            conclusion="Evidence of differences between models" if row["significant"] else "No statistically significant evidence of differences between models"
            report.append(f"{row['subset']}, {row['metric']}: {conclusion} (Friedman chi-square={row['statistic']:.4f}, df=2, n={row['n_units']}, p={row['p_value']:.6g}, Kendall's W={row['kendalls_w']:.4f}).")
    for row in wilcoxons:
        if row["category"]=="Overall" and row["significant"]:
            report.append(f"{row['subset']}, {row['metric']}: {row['model_a']} vs {row['model_b']}, Holm-adjusted p={row['p_holm']:.6g}, rank-biserial r={row['rank_biserial']:.4f}; {row['direction']}. Mean A-B={row['mean_difference_a_minus_b']:.6g}.")
    report.append("Absence of significance does not establish equivalence. These results describe this confirmed execution and its sampled origins, not all possible documents.")
    for sheet,table in tables.items():report.extend(["## "+sheet,markdown_table(table)])
    manifest={"run_id":run_id,"confirmed_new_run":confirmed,"seed":SEED,"iterations":ITERATIONS,"alpha":ALPHA,
              "versions":{"python":platform.python_version(),"pandas":pd.__version__,"numpy":np.__version__,"scipy":scipy.__version__,"statsmodels":statsmodels.__version__},"inputs":inputs}
    report.extend(["## Reproducibility", "```json",json.dumps(manifest,indent=2),"```"])
    (output/"statistical_report.md").write_text("\n\n".join(report)+"\n",encoding="utf-8")
    print(f"Analyzed {len(subsets)} subsets; {len(issues)} unavailable. Output: {output}")
    for issue in issues: print(f"Unavailable: {issue['subset']}: {issue['reason']}")
    return tables


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--experiments",type=Path,default=Path(__file__).resolve().parents[2]/"experimento")
    cli.add_argument("--output",type=Path,help="Defaults to ../experimento/statistical_analysis/RUN_ID")
    cli.add_argument("--run-id",required=True)
    cli.add_argument("--confirm-new-run",action="store_true")
    cli.add_argument("--origin-map",type=Path,help="Optional CSV: subset,filename,origin_id; subset uses English names")
    args=cli.parse_args()
    if Path(args.run_id).name!=args.run_id or args.run_id in (".",".."):
        cli.error("run-id must be a single directory name")
    run(args.experiments,args.output or args.experiments/"statistical_analysis"/args.run_id,args.run_id,args.confirm_new_run,args.origin_map)


if __name__=="__main__":main()
