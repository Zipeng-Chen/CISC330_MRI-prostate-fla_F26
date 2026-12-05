
import unittest
from pathlib import Path

import numpy as np

from mri_to_robot_transform.registration import MARKERS

from marker_localization.marker_localization import (
    load_mri_data,
    smooth_signal,
    estimate_peak_center,
    detect_peaks,
    detect_projection_peaks,
    marker_distances,
    axis_assignments,
    associate_markers,
    localize_markers,
    orientation_error,
    resolve_ambiguity
)

from marker_localization.examples import (
    predicted_marker_positions,
    approximate_orientations
)


DATA_DIRECTORY = Path(__file__).parent / "data"


class TestMarkerLocalization(unittest.TestCase):

    def test_load_mri_data(self):
        """Verify CSV dimensions and normalized intensities."""

        positions, signals = load_mri_data(
            DATA_DIRECTORY / "Case-1-ideal_home.csv"
        )

        self.assertEqual(positions.shape, (250,))
        self.assertEqual(signals.shape, (250, 3))

        np.testing.assert_allclose(
            np.diff(positions),
            1.0
        )

        self.assertTrue(np.all(signals >= 0))
        self.assertTrue(np.all(signals <= 1))

    def test_smooth_constant_signal(self):
        """Smoothing should preserve a constant signal."""

        signal = np.full(10, 0.5)

        np.testing.assert_allclose(
            smooth_signal(signal),
            signal
        )

    def test_peak_center(self):
        """A symmetric peak should retain its centre."""

        positions = np.array([-1.0, 0.0, 1.0])
        signal = np.array([0.2, 1.0, 0.2])

        center = estimate_peak_center(
            positions,
            signal,
            1
        )

        self.assertAlmostEqual(center, 0.0)

    def test_synthetic_peak_detection(self):
        """Detect two separated synthetic marker peaks."""

        positions = np.arange(-50.0, 51.0)

        signal = (
            0.05
            + 0.8 * np.exp(
                -0.5 * ((positions + 20) / 2) ** 2
            )
            + 0.6 * np.exp(
                -0.5 * ((positions - 15) / 2) ** 2
            )
        )

        peaks = detect_peaks(positions, signal)

        np.testing.assert_allclose(
            peaks,
            [-20.0, 15.0],
            atol=0.5
        )

    def test_reference_marker_distances(self):
        """Verify the known rigid marker geometry."""

        expected = [
            60.0,
            np.sqrt(8900),
            np.sqrt(6500)
        ]

        np.testing.assert_allclose(
            marker_distances(MARKERS),
            expected
        )

    def test_overlapping_axis_assignments(self):
        """Allow multiple markers to share a projection."""

        self.assertEqual(
            len(axis_assignments([0.0])),
            1
        )

        self.assertEqual(
            len(axis_assignments([-10.0, 10.0])),
            6
        )

        self.assertEqual(
            len(axis_assignments([-10.0, 0.0, 10.0])),
            6
        )

    def test_ideal_marker_association(self):
        """Recover the ideal geometry using exact projections."""

        peaks = {
            "X": np.unique(MARKERS[:, 0]),
            "Y": np.unique(MARKERS[:, 1]),
            "Z": np.unique(MARKERS[:, 2])
        }

        result = associate_markers(peaks)

        self.assertAlmostEqual(
            result["geometry_error_mm"],
            0.0
        )

        resolved = resolve_ambiguity(
            result,
            np.eye(3)
        )

        np.testing.assert_allclose(
            resolved["markers"],
            MARKERS,
            atol=1e-9
        )

    def test_orientation_error(self):
        """Matching orientations should produce zero error."""

        error = orientation_error(
            MARKERS,
            np.eye(3)
        )

        self.assertAlmostEqual(
            error,
            0.0,
            places=5
        )

    def test_projection_peak_counts(self):
        """Verify detected peak counts for all datasets."""

        expected_counts = {
            "Case-1-ideal_home.csv": (1, 3, 2),
            "Case-2-rx30.csv": (1, 2, 3),
            "Case-3-rx30_ry30.csv": (3, 2, 3),
            "Case-4-rx30_rz15.csv": (2, 2, 3)
        }

        for filename, expected in expected_counts.items():

            with self.subTest(filename=filename):

                positions, signals = load_mri_data(
                    DATA_DIRECTORY / filename
                )

                peaks = detect_projection_peaks(
                    positions,
                    signals
                )

                counts = tuple(
                    len(peaks[axis])
                    for axis in ("X", "Y", "Z")
                )

                self.assertEqual(counts, expected)

    def test_geometry_ambiguity(self):
        """Verify that geometric ambiguity is identified."""

        result = localize_markers(
            DATA_DIRECTORY / "Case-4-rx30_rz15.csv"
        )

        count = sum(
            np.isclose(
                error,
                result["geometry_error_mm"],
                atol=1e-9,
                rtol=0
            )
            for error, _ in result["candidates"]
        )

        self.assertEqual(count, 4)

    def test_orientation_assisted_association(self):
        """Verify that orientation resolves the X30 Z15 case."""

        filename = "Case-4-rx30_rz15.csv"

        result = localize_markers(
            DATA_DIRECTORY / filename
        )

        resolved = resolve_ambiguity(
            result,
            approximate_orientations()[filename]
        )

        markers = resolved["markers"]

        self.assertLess(
            markers[1, 0],
            markers[0, 0]
        )

        self.assertAlmostEqual(
            markers[0, 0],
            markers[2, 0]
        )

    def test_all_case_localization(self):
        """Check localization against observed regression limits."""

        predictions = predicted_marker_positions()
        orientations = approximate_orientations()

        for filename, expected in predictions.items():

            with self.subTest(filename=filename):

                result = localize_markers(
                    DATA_DIRECTORY / filename
                )

                resolved = resolve_ambiguity(
                    result,
                    orientations[filename]
                )

                errors = np.linalg.norm(
                    resolved["markers"] - expected,
                    axis=1
                )

                self.assertLess(
                    np.max(errors),
                    4.5
                )

                self.assertLess(
                    resolved["geometry_error_mm"],
                    2.0
                )


if __name__ == "__main__":
    unittest.main()
