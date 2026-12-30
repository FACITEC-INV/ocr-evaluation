import argparse
from pathlib import Path
from datetime import datetime
import mimetypes
import pandas as pd

import os
import requests
import csv
import json
import time

# -----------------------------
# Configuration
# -----------------------------
API_URL = "http://127.0.0.1:8000/ocr/"
BASE_DIR = Path(__file__).resolve().parent
INPUT_FOLDER = BASE_DIR.parent / "ci"
OUTPUT_CSV = BASE_DIR / "resultados.csv"
OUTPUT_RAW_CSV = BASE_DIR / "resultados_raw.csv"

VALID_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff")
METRICS = ["load_time_s", "gpu_load_peak_mb", "inference_time_s", "gpu_inference_peak_mb"]

# -----------------------------
# Process images
# -----------------------------
def process_images(input_folder=None, output_folder=None, api_url=None):
    input_folder = Path(input_folder).expanduser().resolve() if input_folder is not None else INPUT_FOLDER
    output_folder = Path(output_folder).expanduser().resolve() if output_folder is not None else BASE_DIR
    if not input_folder.is_dir():
        raise NotADirectoryError(f"Input folder does not exist: {input_folder}")
    output_folder.mkdir(parents=True, exist_ok=True)
    output_csv = output_folder / "resultados.csv"
    output_raw_csv = output_folder / "resultados_raw.csv"
    api_url = api_url or API_URL
    measurements = []
    filenames = sorted(f for f in os.listdir(input_folder) if f.lower().endswith(VALID_EXTENSIONS) and (input_folder / f).is_file())

    print(f"{len(filenames)} images found")

    # CSV with separate fields
    with open(output_csv, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow([
            "filename",
            "surnames",
            "given_names",
            "date_of_birth",
            "place_of_birth",
            "expiration_date",
            "sex",
            "document_number"
        ])

        # CSV with raw output
        with open(output_raw_csv, mode="w", newline="", encoding="utf-8") as raw_file:
            raw_writer = csv.writer(raw_file)
            raw_writer.writerow(["filename", "raw_json"])

            for i, filename in enumerate(filenames, start=1):
                image_path = input_folder / filename

                print(f"\n ({i}/{len(filenames)}) Processing: {filename}")

                measurement = {"filename": filename, **dict.fromkeys(METRICS), "error": ""}
                measurements.append(measurement)
                try:
                    with open(image_path, "rb") as f:
                        files = {"file": (filename, f, mimetypes.guess_type(filename)[0] or "application/octet-stream")}
                        response = requests.post(api_url, files=files, timeout=600)

                    print(f"REST {api_url} -> HTTP {response.status_code}")
                    print(response.text, flush=True)

                    if response.status_code == 200:
                        data = response.json()
                        benchmark = data["benchmark"]
                        measurement.update({key: benchmark[key] for key in METRICS})
                        items = data.get("json")
                        if not isinstance(items, list) or not items or not isinstance(items[0], dict):
                            raise ValueError("Incompatible response: json must be a nonempty list of DeepSeek results")
                        if "raw" not in items[0] or "parsed" not in items[0]:
                            raise ValueError("Incompatible response: missing raw/parsed; check server URL and model")
                        json_data = items[0]["parsed"]
                        raw_data = items[0]["raw"]
                        if not isinstance(raw_data, str) or not isinstance(json_data, dict):
                            raise ValueError("Incompatible response: raw must be text and parsed must be an object")
                        if not raw_data.strip():
                            print("WARNING: the model returned empty OCR text")
                        elif not any(json_data.values()):
                            print("WARNING: raw text exists but no fields were parsed; check labels and format")

                        # Save separate fields
                        writer.writerow([
                            filename,
                            json_data.get("surnames", ""),
                            json_data.get("given_names", ""),
                            json_data.get("date_of_birth", ""),
                            json_data.get("place_of_birth", ""),
                            json_data.get("expiration_date", ""),
                            json_data.get("sex", ""),
                            json_data.get("document_number", "")
                        ])

                        # Save raw output as a JSON string
                        raw_writer.writerow([filename, json.dumps(raw_data, ensure_ascii=False)])

                        print("OK")

                    else:
                        measurement["error"] = f"HTTP {response.status_code}: {response.text}"
                        print(f"Error HTTP {response.status_code}")
                        writer.writerow([filename] + [""] * 7)
                        raw_writer.writerow([filename, f"ERROR {response.status_code}"])

                except Exception as e:
                    measurement.update(dict.fromkeys(METRICS))
                    measurement["error"] = str(e)
                    print(f"Error: {e}")
                    writer.writerow([filename] + [""] * 7)
                    raw_writer.writerow([filename, f"EXCEPTION {str(e)}"])

                # Optional delay between requests
                time.sleep(0.5)

    df = pd.DataFrame(measurements, columns=["filename", *METRICS, "error"])
    for key in METRICS:
        df[key] = pd.to_numeric(df[key], errors="coerce")
    excel_path = output_folder / f"ocr_benchmark_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    with pd.ExcelWriter(excel_path) as excel:
        df.to_excel(excel, sheet_name="Resultados", index=False)
        df[METRICS].mean().to_frame().T.to_excel(excel, sheet_name="Promedios", index=False)
    print(f"Benchmark: {excel_path}")

    print(f"\n Results saved to:\n- {output_csv}\n- {output_raw_csv}")


# -----------------------------
# Run
# -----------------------------
def main():
    cli = argparse.ArgumentParser(description="OCR and benchmarking in one request per image")
    cli.add_argument("--input", type=Path, default=INPUT_FOLDER, help="Image folder; relative paths start at the working directory")
    cli.add_argument("--output", type=Path, default=BASE_DIR, help="Output folder; created if missing")
    cli.add_argument("--api-url", default=API_URL, help="Model /ocr/ endpoint URL")
    args = cli.parse_args()
    process_images(args.input, args.output, args.api_url)


if __name__ == "__main__":
    main()