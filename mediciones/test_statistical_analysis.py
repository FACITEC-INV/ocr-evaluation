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


if __name__=="__main__":unittest.main()
