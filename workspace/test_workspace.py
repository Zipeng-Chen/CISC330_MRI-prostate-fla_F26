
import unittest
import numpy as np

from inverse_kinematics.inverse import inverse
from forward_kinematics.forward import forward

from workspace.workspace import (
    PROSTATE_CENTER,
    PROSTATE_RADIUS,
    RADIAL_DISTANCE,
    joint_limits,
    is_inside_prostate,
    within_joint_limits,
    sample_prostate,
    validate_workspace
)


class TestWorkspace(unittest.TestCase):

    def test_analytical_joint_limits(self):
        """Verify the analytical results from the README."""
        expected = np.array([
            [-5.0 - 30.0 * np.sqrt(2.0),
             -5.0 + 30.0 * np.sqrt(2.0)],

            [-np.rad2deg(np.arcsin(30.0 / 55.0)),
             np.rad2deg(np.arcsin(30.0 / 55.0))],

            [25.0 * np.sqrt(2.0),
             85.0 * np.sqrt(2.0)]
        ])

        np.testing.assert_allclose(
            joint_limits(), expected, atol=1e-9, rtol=0
        )

    def test_prostate_center(self):
        """Verify that the prostate center is reachable."""
        self.assertTrue(is_inside_prostate(PROSTATE_CENTER))

        settings = inverse(PROSTATE_CENTER)

        self.assertTrue(within_joint_limits(settings))

        np.testing.assert_allclose(
            forward(*settings),
            PROSTATE_CENTER,
            atol=1e-9,
            rtol=0
        )

    def test_translation_extrema(self):
        """Verify minimum and maximum translation."""
        offset = PROSTATE_RADIUS / np.sqrt(2.0)

        min_target = PROSTATE_CENTER + np.array([
            0.0, -offset, -offset
        ])

        max_target = PROSTATE_CENTER + np.array([
            0.0, offset, offset
        ])

        limits = joint_limits()

        self.assertTrue(is_inside_prostate(min_target))
        self.assertTrue(is_inside_prostate(max_target))

        self.assertAlmostEqual(
            inverse(min_target)[0], limits[0, 0], places=9
        )

        self.assertAlmostEqual(
            inverse(max_target)[0], limits[0, 1], places=9
        )

    def test_rotation_extrema(self):
        """Verify the tangent points for axial rotation."""
        radius = PROSTATE_RADIUS
        distance = RADIAL_DISTANCE

        theta = np.arcsin(radius / distance)
        rho = np.sqrt(distance**2 - radius**2)

        limits = joint_limits()

        for sign, index in [(-1, 0), (1, 1)]:
            target = np.array([
                sign * rho * np.sin(theta),
                -rho * np.cos(theta),
                PROSTATE_CENTER[2]
            ])

            self.assertTrue(is_inside_prostate(target))

            self.assertAlmostEqual(
                inverse(target)[1],
                limits[1, index],
                places=9
            )

    def test_insertion_extrema(self):
        """Verify minimum and maximum needle insertion."""
        min_target = PROSTATE_CENTER + np.array([
            0.0, PROSTATE_RADIUS, 0.0
        ])

        max_target = PROSTATE_CENTER + np.array([
            0.0, -PROSTATE_RADIUS, 0.0
        ])

        limits = joint_limits()

        self.assertTrue(is_inside_prostate(min_target))
        self.assertTrue(is_inside_prostate(max_target))

        self.assertAlmostEqual(
            inverse(min_target)[2], limits[2, 0], places=9
        )

        self.assertAlmostEqual(
            inverse(max_target)[2], limits[2, 1], places=9
        )

    def test_outside_prostate(self):
        """Verify that an external target is rejected."""
        target = PROSTATE_CENTER + np.array([
            PROSTATE_RADIUS + 1.0, 0.0, 0.0
        ])

        self.assertFalse(is_inside_prostate(target))

    def test_outside_joint_limits(self):
        """Verify that settings outside each joint limit fail."""
        limits = joint_limits()
        center_settings = np.array(inverse(PROSTATE_CENTER))

        for joint in range(3):
            for bound, offset in [(0, -1.0), (1, 1.0)]:
                settings = center_settings.copy()
                settings[joint] = limits[joint, bound] + offset

                self.assertFalse(within_joint_limits(settings))

    def test_random_workspace_coverage(self):
        """Validate coverage of 10,000 sampled prostate targets."""
        targets = sample_prostate(n=10000, seed=42)
        results = validate_workspace(targets)

        self.assertEqual(results["total_targets"], 10000)
        self.assertEqual(results["reachable_targets"], 10000)
        self.assertEqual(results["coverage_percent"], 100.0)
        self.assertLess(results["max_error_mm"], 1e-9)


if __name__ == "__main__":
    unittest.main()
