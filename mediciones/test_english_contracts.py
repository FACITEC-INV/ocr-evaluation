"""Synthetic checks for English OCR contracts and legacy data compatibility."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from legacy_schema import english_columns, LEGACY_FIELDS
from ocr_ned_evaluation import FIELDS, evaluate, load_csv
from consolidate_benchmarks import read_benchmark

ROOT = Path(__file__).resolve().parent.parent


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class EnglishContractTests(unittest.TestCase):
    def test_legacy_headers_and_ambiguous_input(self):
        frame = pd.DataFrame([{key: "EXAMPLE" for key in LEGACY_FIELDS}])
        self.assertEqual(set(english_columns(frame)), set(LEGACY_FIELDS.values()))
        frame["filename"] = "duplicate.png"
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            english_columns(frame)

    def test_legacy_and_english_evaluate_identically(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            row = {"filename": "example.png", **dict.fromkeys(FIELDS, "EXAMPLE")}
            pd.DataFrame([row]).to_csv(folder / "english.csv", index=False)
            pd.DataFrame([row]).rename(columns={v: k for k, v in LEGACY_FIELDS.items()}).to_csv(folder / "legacy.csv", index=False)
            pd.testing.assert_frame_equal(load_csv(folder / "english.csv"), load_csv(folder / "legacy.csv"))
            detail, _, _ = evaluate(folder / "legacy.csv", folder / "english.csv", folder / "out.xlsx")
            self.assertEqual(detail.EMA_overall.iloc[0], 100)
            self.assertEqual(detail.ned_overall.iloc[0], 0)

    def test_all_parsers_return_english_fields(self):
        lines = ["APELLIDOS", "EXAMPLE_SURNAME", "EXAMPLE_NAME", "FECHA DE NACIMIENTO", "01/01/2000", "0000000"]
        for backend in ["DeepseekOcr", "MinerU", "PaddleOcr"]:
            with self.subTest(backend=backend):
                parser_module = load_module(ROOT / "dev" / backend / "ci_parser.py", backend + "_parser")
                text = "\n".join(lines)
                if backend == "DeepseekOcr":
                    text = "\n".join("<|ref|>text<|/ref|><|det|>[[0,0,1,1]]<|/det|>" + line for line in lines)
                result = parser_module.CIParser().parse(text)
                self.assertEqual(set(result), set(FIELDS))
                self.assertEqual(result["surnames"], "EXAMPLE_SURNAME")
                self.assertEqual(result["given_names"], "EXAMPLE_NAME")
                self.assertEqual(result["document_number"], "0000000")

    def test_batch_clients_preserve_english_fields(self):
        parsed = dict.fromkeys(FIELDS, "EXAMPLE")
        metrics = dict.fromkeys(["load_time_s", "gpu_load_peak_mb", "inference_time_s", "gpu_inference_peak_mb"], 1.0)
        responses = {
            "deepseekocr": {"json": [{"raw": "EXAMPLE", "parsed": parsed}]},
            "mineru": {"json": parsed, "raw_text": "EXAMPLE"},
            "paddleocr": {"json": [{"parsed_texts": parsed, "markdown_texts": "EXAMPLE"}]},
        }
        for backend, payload in responses.items():
            with self.subTest(backend=backend), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                images = folder / "images"
                images.mkdir()
                (images / "example.png").write_bytes(b"synthetic mocked input")
                module = load_module(ROOT / ("test_" + backend) / "batch_ocr_to_csv.py", backend + "_client")
                body = {**payload, "benchmark": metrics}
                class Response:
                    status_code = 200
                    text = json.dumps(body)
                    def json(self):
                        return body
                with patch.object(module.requests, "post", return_value=Response()) as request, patch.object(module.time, "sleep"):
                    module.process_images(images, folder / "output", "http://127.0.0.1:8000/ocr/")
                self.assertEqual(request.call_count, 1)
                frame = load_csv(folder / "output" / "resultados.csv")
                self.assertEqual(frame["given_names"].iloc[0], "EXAMPLE")
                benchmark = next((folder / "output").glob("ocr_benchmark_*.xlsx"))
                self.assertTrue(read_benchmark(benchmark).valid.all())

    def test_historical_benchmark_identifier(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "benchmark.xlsx"
            row = {"archivo": "example.png", "load_time_s": 1, "gpu_load_peak_mb": 1,
                   "inference_time_s": 1, "gpu_inference_peak_mb": 1}
            pd.DataFrame([row]).to_excel(path, sheet_name="Resultados", index=False)
            self.assertEqual(read_benchmark(path).filename.iloc[0], "example.png")


if __name__ == "__main__":
    unittest.main()
