"""Keep author-confirmed model identities consistent without changing metrics."""
import csv
from pathlib import Path
import unittest
import pandas as pd
from model_registry import MODELS, MODEL_IDS, REGISTRY, ALIASES, canonical_model_columns

ROOT = Path(__file__).resolve().parents[1]


class ModelRegistryTests(unittest.TestCase):
    def test_confirmed_versions_and_hugging_face_ids(self):
        self.assertEqual(MODELS, {"deepseek": "DeepSeek-OCR 2", "mineru": "MinerU2.5-Pro", "paddleocr": "PaddleOCR-VL-1.6"})
        self.assertEqual(MODEL_IDS, {"DeepSeek-OCR 2": "deepseek-ai/DeepSeek-OCR-2", "MinerU2.5-Pro": "opendatalab/MinerU2.5-Pro-2605-1.2B", "PaddleOCR-VL-1.6": "PaddlePaddle/PaddleOCR-VL-1.6"})
        self.assertEqual(REGISTRY["version_source"], "user_confirmation")
        self.assertTrue(all(entry["weight_revision"] is None for entry in REGISTRY["models"]))

    def test_legacy_names_preserve_numeric_results(self):
        old, new = next(iter(ALIASES.items()))
        source = pd.DataFrame({"model": [old], "model_a": [old], "direction": [old+" has better mean"], "p_value": [0.00123456789], "statistic": [23.125]})
        actual = canonical_model_columns(source)
        self.assertEqual(actual.model.iloc[0], new)
        self.assertEqual(actual.model_a.iloc[0], new)
        self.assertEqual(actual.direction.iloc[0], new+" has better mean")
        pd.testing.assert_series_equal(source.p_value, actual.p_value)
        pd.testing.assert_series_equal(source.statistic, actual.statistic)
        self.assertEqual(source.model.iloc[0], old)

    def test_all_published_model_columns_use_confirmed_versions(self):
        for path in (ROOT/"artifacts").rglob("*.csv"):
            with path.open(encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream)
                columns = set(reader.fieldnames) & {"model", "model_a", "model_b"}
                for row in reader:
                    for column in columns:
                        self.assertIn(row[column], MODEL_IDS, (path.name, column))
                    if "hugging_face_id" in row:
                        self.assertEqual(row["hugging_face_id"], MODEL_IDS[row["model"]])


if __name__ == "__main__": unittest.main()
