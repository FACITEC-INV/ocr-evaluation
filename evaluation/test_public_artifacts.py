"""Check publication boundaries and the consistency of exported research tables."""
import json
from pathlib import Path
import unittest
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
FIELDS = ["surnames", "given_names", "place_of_birth", "sex", "date_of_birth", "expiration_date", "document_number"]


@unittest.skipUnless(ARTIFACTS.exists(), "Published artifacts are not present")
class PublicArtifactTests(unittest.TestCase):
    def test_real_metadata_has_no_source_identifiers_or_text(self):
        allowed = {"dataset", "image_id", "origin_id", "transformation", "severity", "width", "height", "seed", "seed_status", "transformation_parameters"}
        for dataset in ["real_original", "real_augmented"]:
            table = pd.read_csv(ARTIFACTS / "datasets" / (dataset+"_metadata.csv"))
            self.assertEqual(set(table.columns), allowed | ({"experiment_seed", "experiment_seed_source"} if dataset == "real_augmented" else set()))
            self.assertTrue(table.image_id.str.fullmatch(r"R[0-9]{4}(?:_T0[1-68]_(?:mild|moderate|severe))?").all())
            self.assertFalse((ARTIFACTS / "datasets" / (dataset+"_ground_truth.csv")).exists())

    def test_metric_values_and_field_exact_matches(self):
        table = pd.read_csv(ARTIFACTS / "results/per_image_metrics.csv")
        self.assertFalse(table.duplicated(["dataset", "model", "image_id"]).any())
        self.assertTrue(table[FIELDS].ge(0).all().all())
        self.assertTrue(table[FIELDS].le(1).all().all())
        self.assertTrue(np.array_equal(table[["EMA_"+f for f in FIELDS]].to_numpy(), table[FIELDS].eq(0).to_numpy()*100))
        self.assertFalse(any(name in table.columns for name in ["filename", "raw", "raw_json", "error", "source", "path"]))

    def test_synthetic_origin_links_and_truth(self):
        base = pd.read_csv(ARTIFACTS / "datasets/synthetic_original_ground_truth.csv", dtype=str).set_index("image_id")
        children = pd.read_csv(ARTIFACTS / "datasets/synthetic_augmented_ground_truth.csv", dtype=str)
        self.assertTrue(set(children.origin_id).issubset(base.index))
        for row in children.to_dict("records"):
            self.assertEqual([row[f] for f in FIELDS], base.loc[row["origin_id"], FIELDS].tolist())
        self.assertEqual(set(children.groupby("origin_id").size()), {7})

    def test_transform_summaries_use_matching_populations(self):
        details = pd.read_csv(ARTIFACTS / "results/per_image_metrics.csv")
        summary = pd.read_csv(ARTIFACTS / "summaries/by_transformation.csv")
        for row in summary.itertuples(index=False):
            part = details.loc[details.dataset.eq(row.dataset) & details.model.eq(row.model) & details.transformation.eq(row.transformation) & details.severity.eq(row.severity)]
            self.assertEqual(len(part), row.n_images)
            self.assertAlmostEqual(part.ned_overall.mean(), row.ned_overall)
            self.assertAlmostEqual(part.EMA_overall.mean(), row.EMA_overall)

    def test_unknown_historical_seeds_are_explicit(self):
        for path in (ARTIFACTS / "datasets").glob("*_metadata.csv"):
            frame = pd.read_csv(path)
            self.assertTrue(frame.seed.isna().all())
            self.assertTrue(frame.seed_status.eq("not_recovered").all())
        self.assertEqual(json.loads((ARTIFACTS / "manifest.json").read_text())["generation_seeds"], "per_image_seeds_not_recovered")

    def test_confirmed_experiment_seeds_preserve_unknown_per_image_seeds(self):
        manifest = json.loads((ARTIFACTS / "manifest.json").read_text())
        self.assertEqual(manifest["confirmed_experiment_seeds"], {"real_augmented": 42, "synthetic_original": 42, "synthetic_augmented": 42})
        real = pd.read_csv(ARTIFACTS / "datasets/real_augmented_metadata.csv")
        self.assertTrue(real.experiment_seed.eq(42).all())
        self.assertTrue(real.seed.isna().all())
        for dataset in ["synthetic_original", "synthetic_augmented"]:
            frame = pd.read_csv(ARTIFACTS / "datasets" / (dataset+"_metadata.csv"))
            self.assertTrue(frame.experiment_seed.eq(42).all())
            self.assertTrue(frame.experiment_seed_source.eq("user_confirmation").all())
            self.assertTrue(frame.seed.isna().all())


if __name__ == "__main__": unittest.main()
