"""Check seeded rendering and the deterministic historical transformation subset."""
import unittest
import numpy as np
from generation.synthetic import render, reference_layout
from generation.augmentation import transform
from generation.schemas import Transform
from generation.research_schemas import ACTIVE_RESEARCH_CODES, RESEARCH_TRANSFORMS


class GenerationTests(unittest.TestCase):
    def test_seeded_rendering_is_repeatable(self):
        first, truth, spatial = render(reference_layout(), 42)
        second, other, regions = render(reference_layout(), 42)
        self.assertEqual(truth, other)
        self.assertEqual(spatial, regions)
        self.assertEqual(first.tobytes(), second.tobytes())

    def test_new_seed_changes_synthetic_values(self):
        _, first, _ = render(reference_layout(), 42)
        _, second, _ = render(reference_layout(), 43)
        self.assertNotEqual(first, second)

    def test_selected_fixed_operations_do_not_depend_on_seed(self):
        image, _, _ = render(reference_layout(), 42)
        for code in ACTIVE_RESEARCH_CODES:
            with self.subTest(code=code):
                spec = RESEARCH_TRANSFORMS[code]
                step = Transform(name=spec["operation"], minimum=spec["values"][0], maximum=spec["values"][0])
                first, _, _ = transform(image, [], [step], 0)
                second, _, _ = transform(image, [], [step], 9999)
                self.assertTrue(np.array_equal(np.asarray(first), np.asarray(second)))


if __name__ == "__main__": unittest.main()
