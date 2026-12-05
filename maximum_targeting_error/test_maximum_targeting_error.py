
import unittest

from maximum_targeting_error.maximum_targeting_error import (
    maximum_tre,
    is_fully_covered
)


class TestMaximumTargetingError(unittest.TestCase):

    def test_maximum_tre(self):
        """Verifies analytical maximum TRE of 3 mm."""
        self.assertAlmostEqual(maximum_tre(), 3.0, places=9)

    def test_zero_tre(self):
        """Verifies coverage when both centres coincide."""
        self.assertTrue(is_fully_covered(0.0))

    def test_below_maximum_tre(self):
        """Verifies coverage below the maximum TRE."""
        self.assertTrue(is_fully_covered(2.999))

    def test_at_maximum_tre(self):
        """Verifies complete coverage at internal tangency."""
        self.assertTrue(is_fully_covered(3.0))

    def test_above_maximum_tre(self):
        """Verifies incomplete coverage above the maximum TRE."""
        self.assertFalse(is_fully_covered(3.001))

    def test_equal_diameters(self):
        """Verifies zero allowable TRE for equal sphere sizes."""
        self.assertEqual(maximum_tre(6.0, 6.0), 0.0)

        self.assertTrue(is_fully_covered(0.0, 6.0, 6.0))
        self.assertFalse(is_fully_covered(0.001, 6.0, 6.0))

    def test_larger_lesion(self):
        """Rejects lesions larger than ablation zone."""
        with self.assertRaises(ValueError):
            maximum_tre(6.0, 12.0)

    def test_invalid_diameters(self):
        """Rejects nonpositive, nonfinite diameters."""
        invalid_cases = [
            (0.0, 6.0),
            (12.0, 0.0),
            (-12.0, 6.0),
            (12.0, -6.0),
            (float("nan"), 6.0),
            (12.0, float("inf"))
        ]

        for ablation, lesion in invalid_cases:
            with self.subTest(ablation=ablation, lesion=lesion):
                with self.assertRaises(ValueError):
                    maximum_tre(ablation, lesion)

    def test_invalid_tre(self):
        """Rejects negative, nonfinite targeting errors."""
        for tre in [-1.0, float("nan"), float("inf")]:
            with self.subTest(tre=tre):
                with self.assertRaises(ValueError):
                    is_fully_covered(tre)


if __name__ == "__main__":
    unittest.main()
