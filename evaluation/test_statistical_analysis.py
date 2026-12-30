import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
import statistical_analysis as sa


class StatisticalTests(unittest.TestCase):
    def test_cluster_bootstrap_and_constant(self):
        a,b=sa.bootstrap_means([0,0,1],["a","a","b"],iterations=1000)
        a2,b2=sa.bootstrap_means([0,0,1],["a","a","b"],iterations=1000)
        np.testing.assert_array_equal(a,a2);np.testing.assert_array_equal(b,b2)
        a,b=sa.bootstrap_means([.5]*14,["a"]*7+["b"]*7)
        np.testing.assert_allclose(a,[.5,.5]);np.testing.assert_allclose(b,[.5,.5])
        self.assertAlmostEqual(sa.describe([0,1])["sd"],np.sqrt(.5))

    def test_friedman_and_holm_effect(self):
        matrix=pd.DataFrame({"A":np.arange(20)/100,"B":np.arange(20)/100+.3,"C":np.arange(20)/100+.6})
        f,p=sa.paired_tests(matrix,"NED")
        expected=stats.friedmanchisquare(*[matrix[c] for c in matrix])
        self.assertEqual(f["statistic"],expected.statistic)
        self.assertAlmostEqual(f["kendalls_w"],1)
        self.assertEqual(len(p),3)
        np.testing.assert_allclose([r["p_holm"] for r in p],multipletests([r["p_value"] for r in p],method="holm")[1])
        self.assertEqual(p[0]["rank_biserial"],-1)
        self.assertIn("A has better",p[0]["direction"])
        _,p=sa.paired_tests(matrix,"EMA")
        self.assertIn("B has better",p[0]["direction"])

    def test_degenerate_and_zero_pairs(self):
        f,p=sa.paired_tests(pd.DataFrame(np.ones((10,3))),"NED")
        self.assertEqual(f["status"],"not_testable");self.assertTrue(np.isnan(f["p_value"]));self.assertFalse(p)
        f,p=sa.paired_tests(pd.DataFrame({"A":[0]*20,"B":[0]*20,"C":[1]*20}),"NED")
        self.assertTrue(f["significant"])
        self.assertEqual(p[0]["status"],"all_zero");self.assertEqual(p[0]["p_value"],1)
        self.assertEqual(p[0]["rank_biserial"],0)

    def test_pairing_and_metric_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);folder=root/"original";folder.mkdir()
            pd.DataFrame({"filename":["a","b"]}).to_csv(folder/"gt.csv",index=False)
            for key in sa.MODELS:
                p=folder/"resultado"/key;p.mkdir(parents=True)
                d=pd.DataFrame({"filename":["b","a"],**{c:[.1,.2] for cols in sa.METRIC_COLUMNS.values() for c in cols.values()}})
                d.to_csv(p/"metricas_ned_detalle.csv",index=False)
            with patch.dict(sa.BASE,{"original":("Real original",2,2)}):
                result,_=sa.load_base(root,"original")
                self.assertEqual(len(result),6)
                p=folder/"resultado"/"deepseek"/"metricas_ned_detalle.csv"
                d.loc[0,"ned_overall"]=np.nan;d.to_csv(p,index=False)
                with self.assertRaises(sa.InsufficientData):sa.load_base(root,"original")
                d=d.iloc[:1];d.to_csv(p,index=False)
                with self.assertRaises(sa.InsufficientData):sa.load_base(root,"original")

    def test_explicit_metadata_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"original").mkdir();(root/"aumentada").mkdir()
            pd.DataFrame({"filename":["001.jpg","002.jpg"]}).to_csv(root/"original"/"gt.csv",index=False)
            frame=pd.DataFrame({"original_filename":["001.jpg","001.jpg","002.jpg"],"parent_id":["uuid-a","uuid-a","uuid-b"]})
            frame.to_csv(root/"aumentada"/"gt.csv",index=False)
            mapping,_=sa.metadata_origin_map(root)
            self.assertEqual(dict(zip(mapping.filename,mapping.origin_id)),{"001.jpg":"uuid-a","002.jpg":"uuid-b"})
            frame.loc[1,"parent_id"]="uuid-c"
            frame.to_csv(root/"aumentada"/"gt.csv",index=False)
            with self.assertRaises(sa.InsufficientData):sa.metadata_origin_map(root)

    def test_confirmation_required(self):
        with self.assertRaises(ValueError):sa.run(".","unused","test")


    def test_primary_holm_families_match_supplement(self):
        folder = Path(__file__).resolve().parents[1] / "artifacts/statistics"
        original_f = pd.read_csv(folder / "friedman_results.csv", float_precision="round_trip")
        original_w = pd.read_csv(folder / "wilcoxon_holm_results.csv", float_precision="round_trip")
        f, w = sa.adjust_test_tables(original_f, original_w)
        fp, wp = f.category.eq("Overall"), w.category.eq("Overall")
        self.assertEqual(int(f.loc[fp, "significant"].sum()), 12)
        self.assertEqual(int(w.loc[wp, "significant"].sum()), 32)
        np.testing.assert_allclose(f.loc[fp, "p_holm"], multipletests(f.loc[fp, "p_value"], method="holm")[1])
        np.testing.assert_allclose(w.loc[wp, "p_holm"], multipletests(w.loc[wp, "p_value"], method="holm")[1])
        self.assertTrue(f.loc[fp, "family_size"].eq(12).all())
        self.assertTrue(w.loc[wp, "family_size"].eq(36).all())
        for old, new in [(original_f, f), (original_w, w)]:
            for field in ["p_value", "statistic"]:
                np.testing.assert_array_equal(old[field], new[field])
        for _, group in w.loc[~wp].groupby(["subset", "metric", "category"]):
            np.testing.assert_allclose(group.p_holm, multipletests(group.p_value, method="holm")[1])
        self.assertTrue(f.loc[~fp, "p_holm"].isna().all())
        self.assertTrue(f.loc[~fp, "correction_scope"].eq("unadjusted_exploratory").all())

    def test_incomplete_primary_family_is_not_silently_reduced(self):
        folder = Path(__file__).resolve().parents[1] / "artifacts/statistics"
        f = pd.read_csv(folder / "friedman_results.csv")
        w = pd.read_csv(folder / "wilcoxon_holm_results.csv")
        f = f.drop(f.index[f.category.eq("Overall")][0])
        w = w.drop(w.index[w.category.eq("Overall")][0])
        corrected_f, corrected_w = sa.adjust_test_tables(f, w)
        for table in [corrected_f, corrected_w]:
            primary = table.loc[table.category.eq("Overall")]
            self.assertTrue(primary.p_holm.isna().all())
            self.assertTrue(primary.adjustment_status.eq("insufficient_family").all())
            self.assertFalse(primary.significant.any())

    def test_primary_pair_interpretation_requires_corrected_omnibus(self):
        folder = Path(__file__).resolve().parents[1] / "artifacts/statistics"
        f = pd.read_csv(folder / "friedman_results.csv")
        w = pd.read_csv(folder / "wilcoxon_holm_results.csv")
        f.loc[f.category.eq("Overall"), "p_value"] = .04
        corrected_f, corrected_w = sa.adjust_test_tables(f, w)
        self.assertFalse(corrected_f.loc[corrected_f.category.eq("Overall"), "significant"].any())
        primary = corrected_w.loc[corrected_w.category.eq("Overall")]
        self.assertEqual(int(primary.significant_holm.sum()), 32)
        self.assertFalse(primary.omnibus_significant.any())
        self.assertFalse(primary.significant.any())

    def test_primary_supplement_values_match_published_adjustments(self):
        from decimal import Decimal
        root = Path(__file__).resolve().parents[1]
        f = pd.read_csv(root / "artifacts/statistics/friedman_results.csv", float_precision="round_trip").set_index(["subset", "metric", "category"])
        w = pd.read_csv(root / "artifacts/statistics/wilcoxon_holm_results.csv", float_precision="round_trip").set_index(["subset", "metric", "category", "model_a", "model_b"])
        aliases = {entry["abbreviation"]: entry["display_name"] for entry in sa.REGISTRY["models"]}
        section, header, compared = None, None, 0
        for line in (root / "Supplementary_statistical_tables_complete.md").read_text(encoding="utf-8").splitlines():
            if line.startswith("## Table "):
                section = line.split()[2].rstrip("."); header = None
            if section not in ["S4", "S5"] or not line.startswith("|"): continue
            cells = [v.strip().replace(chr(92), "") for v in line.strip().strip("|").split("|")]
            if all(not v.strip(":- ") for v in cells): continue
            if header is None: header = cells; continue
            row = dict(zip(header, cells))
            if section == "S4":
                ref = f.loc[(row["Subset"], row["Metric"], "Overall")]
                fields = {"Chi-square": "statistic", "Raw p": "p_value", "Holm p": "p_holm", "Kendall W": "kendalls_w"}
            else:
                first, second = row["Pair A\u2013B"].split("\u2013")
                ref = w.loc[(row["Subset"], row["Metric"], "Overall", aliases[first], aliases[second])]
                fields = {"W": "statistic", "Raw p": "p_value", "Holm p": "p_holm", "r": "rank_biserial"}
                self.assertEqual(row["Significant"] == "Yes", bool(ref.significant))
            for label, field in fields.items():
                value = row[label]
                tolerance = float(Decimal(".5") * Decimal(10)**Decimal(value).as_tuple().exponent)
                tolerance += abs(float(ref[field])) * np.finfo(float).eps * 16
                self.assertLessEqual(abs(float(value)-float(ref[field])), tolerance, (section, row, field))
                compared += 1
        self.assertEqual(compared, 192)

    def test_full_pipeline_applies_primary_families_to_public_image_metrics(self):
        root = Path(__file__).resolve().parents[1]
        metrics = pd.read_csv(root/"artifacts/results/per_image_metrics.csv", float_precision="round_trip")
        dataset_names = {"original": "real_original", "aumentada": "real_augmented", "sintetico": "synthetic_original", "sintetico_aum": "synthetic_augmented"}
        columns = [col for group in sa.METRIC_COLUMNS.values() for col in group.values()]
        with tempfile.TemporaryDirectory() as temporary:
            experiments = Path(temporary)/"experiments"
            for folder, dataset in dataset_names.items():
                frame = metrics.loc[metrics.dataset.eq(dataset)]
                population = frame.loc[frame.model.eq(next(iter(sa.MODELS.values())))].copy()
                path = experiments/folder; path.mkdir(parents=True)
                gt = pd.DataFrame({"filename": population.image_id, "image_id": population.image_id})
                if dataset.endswith("augmented"):
                    gt["parent_id"] = population.origin_id
                    gt["original_filename"] = population.origin_id
                    gt["source_type"] = "synthetic_augmented" if dataset.startswith("synthetic") else "augmented"
                gt.to_csv(path/"gt.csv", index=False)
                for key, model in sa.MODELS.items():
                    location = path/"resultado"/key; location.mkdir(parents=True)
                    detail = frame.loc[frame.model.eq(model), ["image_id", *columns]].rename(columns={"image_id": "filename"})
                    detail.to_csv(location/"metricas_ned_detalle.csv", index=False, float_format="%.17g")
            # Reuse a fixed test interval to exercise the full reporting pipeline
            # without resampling historical confidence intervals.
            with patch.object(sa, "bootstrap_means", return_value=(np.array([0.,1.]), np.array([0.,1.]))):
                tables = sa.run(experiments, Path(temporary)/"output", "public-pipeline-check", confirmed=True)
            f, w = tables["Friedman Test"], tables["Wilcoxon-Holm Test"]
            self.assertEqual(int(f.loc[f.category.eq("Overall"), "significant"].sum()), 12)
            self.assertEqual(int(w.loc[w.category.eq("Overall"), "significant"].sum()), 32)
            self.assertTrue(w.loc[w.category.eq("Overall"), "adjustment_status"].eq("complete").all())
            report = (Path(temporary)/"output/statistical_report.md").read_text(encoding="utf-8")
            self.assertIn("complete family of 12 omnibus tests", report)
            self.assertIn("36 planned primary pairwise tests", report)

    def test_adjustment_only_preserves_bootstrap_and_descriptive_files(self):
        import hashlib
        folder = Path(__file__).resolve().parents[1] / "artifacts/statistics"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for filename in ["friedman_results.csv", "wilcoxon_holm_results.csv", "bootstrap_confidence_intervals.csv", "descriptive_statistics.csv"]:
                (root/filename).write_bytes((folder/filename).read_bytes())
            protected = {name: hashlib.sha256((root/name).read_bytes()).hexdigest() for name in ["bootstrap_confidence_intervals.csv", "descriptive_statistics.csv"]}
            sa.adjust_existing_tables(root, root)
            self.assertEqual(protected, {name: hashlib.sha256((root/name).read_bytes()).hexdigest() for name in protected})
            self.assertTrue((root/"multiple_testing_manifest.json").is_file())


class MissingInputTests(unittest.TestCase):
    def test_unavailable_inputs_produce_no_primary_significance_claim(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tables = sa.run(root / "missing", root / "report", "missing-input-check", confirmed=True)
            f = tables["Friedman Test"]
            primary = f.loc[f.category.eq("Overall")]
            self.assertEqual(len(primary), 12)
            self.assertTrue(primary.p_holm.isna().all())
            self.assertTrue(primary.adjustment_status.eq("insufficient_family").all())
            self.assertFalse(primary.significant.any())
            self.assertTrue(tables["Wilcoxon-Holm Test"].empty)


if __name__=="__main__":unittest.main()
