import math
import argparse
from pathlib import Path

import pandas as pd
from rapidfuzz.distance import Levenshtein
from legacy_schema import english_columns

FIELDS = ["surnames", "given_names", "place_of_birth", "sex",
          "date_of_birth", "expiration_date", "document_number"]
GROUPS = {"text": FIELDS[:4], "dates": FIELDS[4:6], "id": FIELDS[6:], "overall": FIELDS}


def exact_from_ned(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= 1:
        raise ValueError(f"Evaluation error: invalid NED {value!r}")
    return int(value == 0)


def add_ema(detail):
    detail = detail.copy()
    for field in FIELDS:
        if field not in detail:
            raise ValueError(f"Evaluation error: missing NED for {field}")
        detail[f"EMA_{field}"] = detail[field].map(exact_from_ned) * 100.0
    for category, fields in GROUPS.items():
        correct = detail[[f"EMA_{f}" for f in fields]].sum(axis=1) / 100
        detail[f"evaluated_{category}"] = len(fields)
        detail[f"correct_{category}"] = correct.astype(int)
        detail[f"incorrect_{category}"] = len(fields) - correct.astype(int)
        detail[f"EMA_{category}"] = correct / len(fields) * 100
    return detail


def ema_summary(detail):
    # Rebuild from per-field NED, rejecting invalid or missing evaluations.
    detail = add_ema(detail)
    rows = []
    for name, fields in {**{f: [f] for f in FIELDS}, **GROUPS}.items():
        evaluated = len(detail) * len(fields)
        correct = int((detail[[f"EMA_{f}" for f in fields]] == 100).to_numpy().sum())
        if not evaluated:
            raise ValueError("Evaluation error: no fields evaluated")
        rows.append({"metric": f"EMA_{name}", "images": len(detail),
                     "evaluated": evaluated, "correct": correct,
                     "incorrect": evaluated - correct, "EMA": correct / evaluated * 100})
    return pd.DataFrame(rows)


def export_reports(output, tables):
    output = Path(output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for name, table in tables.items():
            table.to_excel(writer, sheet_name=name, index=False)
            sheet = writer.sheets[name]
            for column, label in enumerate(table.columns, 1):
                if label == "EMA" or str(label).startswith("EMA_"):
                    for cells in sheet.iter_cols(min_col=column, max_col=column, min_row=2):
                        for cell in cells:
                            cell.number_format = "0.00"
            table.to_csv(output.with_name(f"{output.stem}_{name}.csv"), index=False, encoding="utf-8-sig")
    # Presentation only: CSV and Excel numeric values retain full precision.
    if "ema" in tables:
        table = tables["ema"]
        lines = ["| " + " | ".join(table.columns) + " |", "| " + " | ".join(["---"] * len(table.columns)) + " |"]
        for row in table.itertuples(index=False, name=None):
            lines.append("| " + " | ".join(f"{value:.2f}" if isinstance(value, float) else str(value) for value in row) + " |")
        output.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# =====================================================
# NORMALIZATION
# =====================================================

def normalize(text):
    if pd.isna(text):
        return ""
    return " ".join(str(text).split()).strip().upper()


# =====================================================
# NORMALIZED EDIT DISTANCE
# =====================================================

def normalized_edit_distance(s1, s2):
    if not s1 and not s2:
        return 0.0
    distance = Levenshtein.distance(s1, s2)
    return distance / max(len(s1), len(s2))


# =====================================================
# DATA LOADING
# =====================================================

def load_csv(path, separator=None):
    frame = pd.read_csv(path, sep=separator, engine="python", dtype=str,
                        keep_default_na=False, encoding="utf-8-sig")
    frame = english_columns(frame)
    required = {"filename", "surnames", "given_names", "place_of_birth", "sex",
                "date_of_birth", "expiration_date", "document_number"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"{path}: missing columns: {', '.join(sorted(missing))}")
    if frame.empty:
        raise ValueError(f"{path}: empty CSV")
    frame["filename"] = frame["filename"].str.strip()
    if frame["filename"].eq("").any() or frame["filename"].duplicated().any():
        raise ValueError(f"{path}: filename must contain unique, nonempty values")
    return frame


def evaluate(ground_truth, predictions, output, gt_sep=None, pred_sep=None):
    df_gt = load_csv(ground_truth, gt_sep)
    df_pred = load_csv(predictions, pred_sep)
    # Group using ground-truth metadata only.
    transformations = df_gt.set_index("filename")["transformation"] if "transformation" in df_gt else None
    severities = df_gt.set_index("filename")["severity"] if "severity" in df_gt else None
    df = pd.merge(df_gt, df_pred, on="filename", suffixes=("_gt", "_pred"), validate="one_to_one")
    if df.empty:
        raise ValueError("No matching filename values between ground truth and predictions")
    print(f"Matched: {len(df)}; ground truth without prediction: {len(df_gt) - len(df)}; predictions without ground truth: {len(df_pred) - len(df)}")

    results = []

    # =====================================================
    # PROCESSING
    # =====================================================

    for _, row in df.iterrows():

        fields = {
            "surnames": ("surnames_gt", "surnames_pred", "text"),
            "given_names": ("given_names_gt", "given_names_pred", "text"),
            "place_of_birth": ("place_of_birth_gt", "place_of_birth_pred", "text"),
            "sex": ("sex_gt", "sex_pred", "text"),
            "date_of_birth": ("date_of_birth_gt", "date_of_birth_pred", "date"),
            "expiration_date": ("expiration_date_gt", "expiration_date_pred", "date"),
            "document_number": ("document_number_gt", "document_number_pred", "id")
        }

        ned_by_field = {}
        text_vals, date_vals, id_vals = [], [], []

        for field_name, (gt_col, pred_col, field_type) in fields.items():

            s1 = normalize(row[gt_col])
            s2 = normalize(row[pred_col])

            ned = normalized_edit_distance(s1, s2)
            exact_from_ned(ned)  # Fail explicitly on absent or invalid NED.
            ned_by_field[field_name] = ned

            if field_type == "text":
                text_vals.append(ned)
            elif field_type == "date":
                date_vals.append(ned)
            else:
                id_vals.append(ned)

        # =====================================================
        # AVERAGES
        # =====================================================

        ned_text = sum(text_vals) / len(text_vals) if text_vals else 0
        ned_dates = sum(date_vals) / len(date_vals) if date_vals else 0
        ned_id = sum(id_vals) / len(id_vals) if id_vals else 0

        # OVERALL
        all_vals = text_vals + date_vals + id_vals
        ned_overall = sum(all_vals) / len(all_vals) if all_vals else 0

        results.append({
            "filename": row["filename"],
            "transformation": (normalize(transformations[row["filename"]]) or "original") if transformations is not None else "original",
            "severity": normalize(severities[row["filename"]]) if severities is not None else "",
            "ned_text": ned_text,
            "ned_dates": ned_dates,
            "ned_id": ned_id,
            "ned_overall": ned_overall,
            **ned_by_field
        })


    # =====================================================
    # RESULTS
    # =====================================================

    df_results = add_ema(pd.DataFrame(results))

    df_summary = pd.DataFrame({
        "metric": ["ned_text", "ned_dates", "ned_id", "ned_overall"],
        "mean": [
            df_results["ned_text"].mean(),
            df_results["ned_dates"].mean(),
            df_results["ned_id"].mean(),
            df_results["ned_overall"].mean()
        ]
    })


    df_ema = ema_summary(df_results)
    export_reports(output, {"detalle": df_results, "resumen": df_summary, "ema": df_ema})
    print(f"File generated: {output}")
    return df_results, df_summary, df_ema


def main():
    cli = argparse.ArgumentParser(description="Evaluate NED against normalized OCR predictions")
    cli.add_argument("--ground-truth", required=True, type=Path, help="Ground-truth CSV")
    cli.add_argument("--predictions", "--results", required=True, type=Path, help="Normalized predictions CSV")
    cli.add_argument("--output", type=Path, help="Output workbook; defaults to metricas_ned.xlsx beside predictions")
    cli.add_argument("--gt-sep", help="Ground-truth delimiter; detected automatically by default")
    cli.add_argument("--pred-sep", help="Prediction delimiter; detected automatically by default")
    args = cli.parse_args()
    output = args.output or args.predictions.parent / "metricas_ned.xlsx"
    try:
        evaluate(args.ground_truth, args.predictions, output, args.gt_sep, args.pred_sep)
    except (ValueError, OSError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
