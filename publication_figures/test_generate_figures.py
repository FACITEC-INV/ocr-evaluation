"""Validate statistical source selection, failure cases, and publication exports."""
import copy
import importlib.util
import json
from pathlib import Path
import re
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd
from PIL import Image
import matplotlib.pyplot as plt
from matplotlib.text import Text

SPEC = importlib.util.spec_from_file_location("publication_generator", Path(__file__).with_name("generate_figures.py"))
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
OUTPUT = Path(__file__).resolve().parent


class PublicationFigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = MODULE.load_inputs(MODULE.ROOT / "artifacts")
        cls.data, cls.report = MODULE.validate_and_prepare(cls.tables)

    def test_origin_counts_and_existing_intervals(self):
        self.assertEqual(len(self.data['overall_recognition_ci']), 36)
        self.assertEqual(len(self.data['source_level_recognition']), 450)
        self.assertEqual(len(self.data['source_level_boxplot_statistics']), 12)
        self.assertEqual(len(self.data['category_recognition']), 36)
        self.assertTrue(self.data['source_level_recognition'].n_images.eq(8).all())
        counts = self.data['source_level_recognition'].groupby(['subset', 'model']).size()
        self.assertEqual(set(counts.loc['Real combined']), {50})
        self.assertEqual(set(counts.loc['Synthetic combined']), {100})
        self.assertLess(self.report['max_absolute_difference'], MODULE.ATOL)
        self.assertFalse(self.report['bootstrap_recalculated'])

    def test_legacy_model_family_inputs_use_confirmed_display_names(self):
        import tempfile
        reverse = {entry["display_name"]: entry["legacy_label"] for entry in MODULE.MODEL_REGISTRY["models"]}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name, relative in MODULE.SOURCES.items():
                path = root/relative; path.parent.mkdir(parents=True, exist_ok=True)
                frame = self.tables[name].copy()
                frame["model"] = frame.model.replace(reverse)
                frame.to_csv(path, index=False, float_format="%.17g")
            actual, report = MODULE.validate_and_prepare(MODULE.load_inputs(root))
            self.assertEqual(set(actual["overall_recognition_ci"].model), set(MODULE.MODELS))
            self.assertTrue(report["passed"])

    def test_duplicate_image_is_rejected(self):
        tables = copy.deepcopy(self.tables)
        tables['metrics'] = pd.concat([tables['metrics'], tables['metrics'].iloc[[0]]], ignore_index=True)
        with self.assertRaisesRegex(MODULE.ValidationError, 'Duplicate per-image'):
            MODULE.validate_and_prepare(tables)

    def test_wrong_origin_pairing_is_rejected(self):
        tables = copy.deepcopy(self.tables)
        index = tables['metrics'].index[tables['metrics'].dataset.eq('real_augmented')][0]
        tables['metrics'].loc[index, 'origin_id'] = 'R9999'
        with self.assertRaises(MODULE.ValidationError): MODULE.validate_and_prepare(tables)

    def test_missing_origin_interval_cannot_fall_back_to_image_level(self):
        tables = copy.deepcopy(self.tables)
        index = tables['intervals'].index[tables['intervals'].level.eq('origin')][0]
        tables['intervals'] = tables['intervals'].drop(index)
        with self.assertRaisesRegex(MODULE.ValidationError, 'missing or unexpected'):
            MODULE.validate_and_prepare(tables)

    def test_inconsistent_existing_interval_is_rejected(self):
        tables = copy.deepcopy(self.tables)
        index = tables['intervals'].index[tables['intervals'].level.eq('origin')][0]
        tables['intervals'].loc[index, 'ci95_high'] += .01
        with self.assertRaises(MODULE.ValidationError): MODULE.validate_and_prepare(tables)

    def test_invalid_ned_is_rejected(self):
        tables = copy.deepcopy(self.tables)
        tables['metrics'].loc[0, 'ned_overall'] = float('nan')
        with self.assertRaisesRegex(MODULE.ValidationError, 'nonfinite'):
            MODULE.validate_and_prepare(tables)

    def test_boxplot_uses_existing_min_max_not_tukey_fences(self):
        MODULE.style()
        captured = []
        with patch.object(MODULE, 'save', side_effect=lambda fig, *_: captured.append(fig)):
            MODULE.plot_distributions(self.data['source_level_boxplot_statistics'], OUTPUT)
        figure = captured[0]
        # Every panel/model pair uses the existing min/max values as cap endpoints.
        table = self.data['source_level_boxplot_statistics']
        for axis, (prefix, metric) in zip(figure.axes, [('Real','NED'),('Synthetic','NED'),('Real','EMA'),('Synthetic','EMA')]):
            part = table.loc[table.subset.eq(prefix+' combined') & table.metric.eq(metric)].set_index('model')
            for index, model in enumerate(MODULE.MODELS):
                # bxp emits two whiskers, two caps, and one median per box.
                low, high = axis.lines[index*5+2], axis.lines[index*5+3]
                np.testing.assert_allclose(low.get_ydata(), part.loc[model,'min'])
                np.testing.assert_allclose(high.get_ydata(), part.loc[model,'max'])
        plt.close(figure)

    def test_text_is_within_canvas_and_metric_scales_match(self):
        MODULE.style()
        for function, table in [(MODULE.plot_overall, self.data['overall_recognition_ci']), (MODULE.plot_distributions,self.data['source_level_boxplot_statistics']), (MODULE.plot_categories,self.data['category_recognition'])]:
            captured = []
            with patch.object(MODULE, 'save', side_effect=lambda fig, *_: captured.append(fig)):
                function(table, OUTPUT)
            figure = captured[0]; figure.canvas.draw(); renderer = figure.canvas.get_renderer()
            self.assertEqual(figure.axes[0].get_ylim(), figure.axes[1].get_ylim())
            self.assertEqual(figure.axes[2].get_ylim(), (0,100))
            self.assertEqual(figure.axes[3].get_ylim(), (0,100))
            for text in figure.findobj(Text):
                if text.get_visible() and text.get_text():
                    box = text.get_window_extent(renderer)
                    self.assertGreaterEqual(box.x0, -1);self.assertGreaterEqual(box.y0, -1)
                    self.assertLessEqual(box.x1, figure.bbox.width+1);self.assertLessEqual(box.y1, figure.bbox.height+1)
            plt.close(figure)

    def test_exported_files_have_publication_dimensions_and_white_background(self):
        for name in ['figure_03_overall_recognition','figure_04_source_level_distributions','figure_s01_category_recognition']:
            with Image.open(OUTPUT/'figures'/(name+'.png')) as image:
                self.assertLessEqual(abs(image.width-180/25.4*600),1)
                self.assertLessEqual(abs(image.height-130/25.4*600),1)
                self.assertTrue(all(abs(dpi-600)<.05 for dpi in image.info['dpi']))
                for point in [(0,0),(image.width-1,0),(0,image.height-1),(image.width-1,image.height-1)]:
                    self.assertEqual(image.convert('RGB').getpixel(point),(255,255,255))
                if 'A' in image.getbands():self.assertEqual(image.getchannel('A').getextrema(),(255,255))
            pdf=(OUTPUT/'figures'/(name+'.pdf')).read_bytes()
            dimensions = [float(x) for x in re.search(rb'/MediaBox\s*\[([^]]+)\]',pdf).group(1).split()]
            self.assertAlmostEqual(dimensions[2],180/25.4*72,places=5)
            self.assertAlmostEqual(dimensions[3],130/25.4*72,places=5)
            svg=ET.parse(OUTPUT/'figures'/(name+'.svg')).getroot()
            self.assertTrue(svg.findall('.//{http://www.w3.org/2000/svg}text'))

    def test_text_hashes_are_portable_across_git_line_endings(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temporary:
            first, second = Path(temporary)/"lf.csv", Path(temporary)/"crlf.csv"
            first.write_bytes(b"model,value\nexample,1\n")
            second.write_bytes(b"model,value\r\nexample,1\r\n")
            self.assertEqual(MODULE.sha256(first), MODULE.sha256(second))

    def test_manifest_hashes_match_inputs_outputs_and_script(self):
        manifest=json.loads((OUTPUT/'manifest.json').read_text())
        for source in manifest['inputs'].values():
            self.assertEqual(MODULE.sha256(MODULE.ROOT/source['path']),source['sha256'])
        self.assertEqual(MODULE.sha256(OUTPUT/'generate_figures.py'),manifest['script']['sha256'])
        self.assertEqual(MODULE.sha256(MODULE.ROOT/manifest["model_registry"]["path"]), manifest["model_registry"]["sha256"])
        for product in manifest['outputs']:
            self.assertEqual(MODULE.sha256(OUTPUT/product['path']),product['sha256'])


if __name__ == '__main__':unittest.main()
