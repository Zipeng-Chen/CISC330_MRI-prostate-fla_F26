
import unittest

import numpy as np

from targeting_error_simulation.targeting_error_simulation import (
    MARKERS,
    PROSTATE_CENTER,
    PROSTATE_RADIUS,
    MAX_TRE_MM,
    marker_geometry,
    error_amplification,
    sample_workspace,
    is_inside_workspace,
    find_best_worst_targets,
    generate_standard_noise,
    simulate_tre,
    tre_statistics,
    evaluate_sigma,
    sigma_sweep,
    find_maximum_sigma,
    refine_maximum_sigma
)


class TestTargetingErrorSimulation(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Calculate reusable target locations."""

        cls.locations = find_best_worst_targets()

        cls.best_target = cls.locations["best_target"]
        cls.worst_target = cls.locations["worst_target"]

        cls.targets = np.array([
            cls.best_target,
            cls.worst_target
        ])

    # 1. Maximum allowable TRE

    def test_maximum_tre(self):
        """Verify the maximum TRE calculated in Q4."""

        self.assertAlmostEqual(MAX_TRE_MM, 3.0)

    # 2. Analytical marker geometry

    def test_marker_centroid(self):
        """Verify the analytical marker centroid."""

        expected = np.array([
            0.0,
            -70.0 / 3.0,
            -220.0 / 3.0
        ])

        centroid, _, _ = marker_geometry()

        np.testing.assert_allclose(
            centroid,
            expected,
            atol=1e-10
        )

    def test_marker_principal_axes(self):
        """Verify orthonormal principal axes and positive denominators."""

        _, axes, denominators = marker_geometry()

        np.testing.assert_allclose(
            axes.T @ axes,
            np.eye(3),
            atol=1e-10
        )

        self.assertTrue(
            np.all(denominators > 0)
        )

    def test_amplification_at_centroid(self):
        """Verify the analytical amplification at the marker centroid."""

        centroid = MARKERS.mean(axis=0)

        expected = np.sqrt(
            3.0 / len(MARKERS)
        )

        self.assertAlmostEqual(
            error_amplification(centroid),
            expected
        )

    # 3. Workspace sampling

    def test_workspace_grid(self):
        """Verify the number and validity of workspace grid points."""

        targets = sample_workspace(step_mm=1.0)

        self.assertEqual(
            len(targets),
            113081
        )

        distances = np.linalg.norm(
            targets - PROSTATE_CENTER,
            axis=1
        )

        self.assertTrue(
            np.all(
                distances <= PROSTATE_RADIUS + 1e-9
            )
        )

    def test_workspace_membership(self):
        """Verify interior, boundary and exterior target positions."""

        self.assertTrue(
            is_inside_workspace(PROSTATE_CENTER)
        )

        boundary = PROSTATE_CENTER + np.array([
            PROSTATE_RADIUS,
            0.0,
            0.0
        ])

        self.assertTrue(
            is_inside_workspace(boundary)
        )

        outside = PROSTATE_CENTER + np.array([
            PROSTATE_RADIUS + 1.0,
            0.0,
            0.0
        ])

        self.assertFalse(
            is_inside_workspace(outside)
        )

    # 4. Best and worst target locations

    def test_best_worst_inside_workspace(self):
        """Verify both calculated targets lie inside the workspace."""

        self.assertTrue(
            is_inside_workspace(self.best_target)
        )

        self.assertTrue(
            is_inside_workspace(self.worst_target)
        )

    def test_best_worst_amplification(self):
        """Verify the expected analytical amplification factors."""

        self.assertAlmostEqual(
            self.locations["best_amplification"],
            2.386569,
            places=5
        )

        self.assertAlmostEqual(
            self.locations["worst_amplification"],
            3.750272,
            places=5
        )

        self.assertGreater(
            self.locations["worst_amplification"],
            self.locations["best_amplification"]
        )

    def test_extrema_against_workspace_grid(self):
        """Verify refined extrema bound all sampled grid values."""

        targets = sample_workspace(step_mm=1.0)

        amplification = error_amplification(targets)

        self.assertLessEqual(
            self.locations["best_amplification"],
            np.min(amplification) + 1e-10
        )

        self.assertGreaterEqual(
            self.locations["worst_amplification"],
            np.max(amplification) - 1e-10
        )

    # 5. Gaussian marker localization noise

    def test_gaussian_noise_distribution(self):
        """Verify Gaussian noise shape, mean and standard deviation."""

        noise = generate_standard_noise(
            trials=10000,
            seed=42
        )

        self.assertEqual(
            noise.shape,
            (10000, len(MARKERS), 3)
        )

        self.assertLess(
            abs(np.mean(noise)),
            0.02
        )

        self.assertLess(
            abs(np.std(noise) - 1.0),
            0.02
        )

    def test_noise_reproducibility(self):
        """Verify identical seeds produce identical Gaussian samples."""

        first = generate_standard_noise(
            trials=100,
            seed=42
        )

        second = generate_standard_noise(
            trials=100,
            seed=42
        )

        np.testing.assert_array_equal(
            first,
            second
        )

    # 6. Monte Carlo TRE simulation

    def test_perfect_marker_localization(self):
        """Verify zero marker uncertainty produces negligible TRE."""

        errors = simulate_tre(
            self.targets,
            sigma_mm=0.0,
            trials=100
        )

        self.assertEqual(
            errors.shape,
            (100, 2)
        )

        np.testing.assert_allclose(
            errors,
            0.0,
            atol=1e-10
        )

    def test_gaussian_error_propagation(self):
        """Compare simulated RMS TRE with analytical predictions."""

        sigma = 1.0

        result = evaluate_sigma(
            self.targets,
            sigma_mm=sigma,
            trials=5000,
            seed=42
        )

        expected = sigma * error_amplification(
            self.targets
        )

        np.testing.assert_allclose(
            result["rms_mm"],
            expected,
            rtol=0.05
        )

        self.assertGreater(
            result["rms_mm"][1],
            result["rms_mm"][0]
        )

        self.assertGreater(
            result["p95_mm"][1],
            result["p95_mm"][0]
        )

    # 7. Statistical TRE calculations

    def test_tre_statistics(self):
        """Verify statistical calculations using known TRE values."""

        errors = np.array([
            [0.0, 1.0],
            [1.0, 2.0],
            [2.0, 3.0],
            [3.0, 4.0]
        ])

        statistics = tre_statistics(errors)

        np.testing.assert_allclose(
            statistics["mean_mm"],
            [1.5, 2.5]
        )

        np.testing.assert_allclose(
            statistics["rms_mm"],
            [np.sqrt(3.5), np.sqrt(7.5)]
        )

        np.testing.assert_allclose(
            statistics["p95_mm"],
            [2.85, 3.85]
        )

        np.testing.assert_allclose(
            statistics["max_mm"],
            [3.0, 4.0]
        )

        np.testing.assert_allclose(
            statistics["success_percent"],
            [100.0, 75.0]
        )

    def test_rms_mle_conversion(self):
        """Verify conversion from per-coordinate sigma to RMS MLE."""

        result = evaluate_sigma(
            self.targets,
            sigma_mm=1.0,
            trials=100
        )

        self.assertAlmostEqual(
            result["rms_mle_mm"],
            np.sqrt(3.0)
        )

    # 8. Gaussian error sweep

    def test_sigma_sweep(self):
        """Verify the sweep starts at zero and TRE increases."""

        results = sigma_sweep(
            self.best_target,
            self.worst_target,
            max_sigma_mm=1.0,
            step_mm=0.25,
            trials=500,
            seed=42
        )

        sigma_values = [
            result["sigma_mm"]
            for result in results
        ]

        np.testing.assert_allclose(
            sigma_values,
            [0.0, 0.25, 0.5, 0.75, 1.0]
        )

        p95 = np.array([
            result["p95_mm"]
            for result in results
        ])

        np.testing.assert_allclose(
            p95[0],
            0.0,
            atol=1e-10
        )

        self.assertTrue(
            np.all(np.diff(p95, axis=0) > 0)
        )

    # 9. Maximum tolerable marker localization uncertainty

    def test_threshold_detection(self):
        """Verify the last passing and first failing sigma values."""

        results = [
            {
                "sigma_mm": 0.0,
                "p95_mm": np.array([0.0, 0.0])
            },
            {
                "sigma_mm": 0.4,
                "p95_mm": np.array([1.6, 2.7])
            },
            {
                "sigma_mm": 0.5,
                "p95_mm": np.array([2.1, 3.3])
            },
            {
                "sigma_mm": 0.8,
                "p95_mm": np.array([3.3, 5.3])
            }
        ]

        crossing = find_maximum_sigma(
            results,
            target_index=1
        )

        self.assertTrue(
            crossing["threshold_found"]
        )

        self.assertAlmostEqual(
            crossing["last_passing"]["sigma_mm"],
            0.4
        )

        self.assertAlmostEqual(
            crossing["first_failing"]["sigma_mm"],
            0.5
        )

    def test_exact_threshold_is_accepted(self):
        """Verify TRE equal to 3 mm satisfies the Q4 condition."""

        results = [
            {
                "sigma_mm": 0.0,
                "p95_mm": np.array([0.0, 0.0])
            },
            {
                "sigma_mm": 0.4,
                "p95_mm": np.array([2.0, 3.0])
            },
            {
                "sigma_mm": 0.5,
                "p95_mm": np.array([2.5, 3.1])
            }
        ]

        crossing = find_maximum_sigma(
            results,
            target_index=1
        )

        self.assertAlmostEqual(
            crossing["last_passing"]["sigma_mm"],
            0.4
        )

    def test_threshold_refinement(self):
        """Verify refined tolerances satisfy the acceptance criterion."""

        trials = 1000
        seed = 42

        results = sigma_sweep(
            self.best_target,
            self.worst_target,
            max_sigma_mm=1.0,
            step_mm=0.2,
            trials=trials,
            seed=seed
        )

        best = refine_maximum_sigma(
            self.best_target,
            self.worst_target,
            results,
            target_index=0,
            step_mm=0.01,
            trials=trials,
            seed=seed
        )

        worst = refine_maximum_sigma(
            self.best_target,
            self.worst_target,
            results,
            target_index=1,
            step_mm=0.01,
            trials=trials,
            seed=seed
        )

        for tolerance in (best, worst):

            self.assertLessEqual(
                tolerance["p95_tre_mm"],
                MAX_TRE_MM
            )

            self.assertGreater(
                tolerance["first_failing_p95_mm"],
                MAX_TRE_MM
            )

            interval = (
                tolerance["first_failing_sigma_mm"]
                - tolerance["maximum_sigma_mm"]
            )

            self.assertLessEqual(
                interval,
                0.01 + 1e-9
            )

        self.assertGreater(
            best["maximum_sigma_mm"],
            worst["maximum_sigma_mm"]
        )

    # 10. Invalid input handling

    def test_invalid_inputs(self):
        """Verify invalid simulation parameters are rejected."""

        with self.assertRaises(ValueError):
            sample_workspace(step_mm=0.0)

        with self.assertRaises(ValueError):
            generate_standard_noise(trials=0)

        with self.assertRaises(ValueError):
            simulate_tre(
                self.targets,
                sigma_mm=-1.0
            )

        with self.assertRaises(ValueError):
            simulate_tre(
                self.targets,
                sigma_mm=np.nan
            )

        with self.assertRaises(ValueError):
            simulate_tre(
                [1000.0, 1000.0, 1000.0],
                sigma_mm=1.0
            )

        with self.assertRaises(ValueError):
            tre_statistics(
                np.array([-1.0, 2.0])
            )


if __name__ == "__main__":
    unittest.main()
