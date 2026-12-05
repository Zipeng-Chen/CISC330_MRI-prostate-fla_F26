
import unittest

import numpy as np

from targeting_workflow.targeting_workflow import (
    TARGETS,
    MARKERS,
    HOME_SETTINGS,
    HOME_TRANSFORM,
    NUMERICAL_TOLERANCE,
    validate_target,
    predict_marker_positions,
    marker_distances,
    marker_geometry_error,
    recover_registration,
    registration_error,
    needle_trajectory,
    home_configuration,
    calculate_target_configuration,
    calculate_all_configurations,
    validate_configuration,
    validate_workflow,
)

from forward_kinematics.forward import shaft_pose

from mri_to_robot_transform.registration import (
    transform_points,
)


class TestTargetingWorkflow(unittest.TestCase):

    def setUp(self):

        self.configurations = calculate_all_configurations()

        self.tolerance = NUMERICAL_TOLERANCE

    # 1. Experimental geometry tests

    def test_prescribed_targets(self):

        expected = {
            "T1": [-10.0, -50.0, 55.0],
            "T2": [10.0, -60.0, 55.0],
            "T3": [10.0, -55.0, 40.0],
        }

        self.assertEqual(
            set(TARGETS),
            set(expected),
        )

        for name, target in expected.items():

            np.testing.assert_array_equal(
                TARGETS[name],
                target,
            )

    def test_home_settings(self):

        self.assertEqual(
            HOME_SETTINGS,
            (0.0, 0.0, 0.0),
        )

    def test_home_registration(self):

        config = home_configuration()

        np.testing.assert_allclose(
            config["mri_to_robot_transform"],
            HOME_TRANSFORM,
            atol=self.tolerance,
            rtol=0.0,
        )

    def test_home_needle_retracted(self):

        config = home_configuration()

        self.assertEqual(
            config["insertion_mm"],
            0.0,
        )

        np.testing.assert_allclose(
            config["needle_tip"],
            np.zeros(3),
            atol=self.tolerance,
            rtol=0.0,
        )

    # 2. Target validation tests

    def test_targets_inside_workspace(self):

        for name, target in TARGETS.items():

            with self.subTest(target=name):

                np.testing.assert_array_equal(
                    validate_target(target),
                    target,
                )

    def test_outside_workspace_rejected(self):

        with self.assertRaises(ValueError):

            validate_target([100.0, 100.0, 100.0])

    def test_invalid_target_coordinates(self):

        invalid_targets = [
            [1.0, 2.0],
            [1.0, 2.0, 3.0, 4.0],
            [np.nan, -50.0, 55.0],
            [np.inf, -50.0, 55.0],
        ]

        for target in invalid_targets:

            with self.subTest(target=target):

                with self.assertRaises(ValueError):

                    validate_target(target)

    # 3. Inverse kinematics tests

    def test_target_joint_configurations(self):

        expected = {
            "T1": (
                4.009804864,
                -11.309932474,
                72.111025509,
            ),
            "T2": (
                -5.827625303,
                9.462322208,
                86.023252670,
            ),
            "T3": (
                -15.901699437,
                10.304846469,
                79.056941504,
            ),
        }

        for name, settings in expected.items():

            with self.subTest(target=name):

                config = self.configurations[name]

                actual = [
                    config["translation_mm"],
                    config["rotation_deg"],
                    config["insertion_mm"],
                ]

                np.testing.assert_allclose(
                    actual,
                    settings,
                    atol=1e-6,
                    rtol=0.0,
                )

    def test_target_joint_limits(self):

        for name in TARGETS:

            with self.subTest(target=name):

                self.assertTrue(
                    self.configurations[name][
                        "within_joint_limits"
                    ]
                )

    def test_forward_inverse_consistency(self):

        for name, target in TARGETS.items():

            with self.subTest(target=name):

                config = self.configurations[name]

                np.testing.assert_allclose(
                    config["needle_tip"],
                    target,
                    atol=self.tolerance,
                    rtol=0.0,
                )

                self.assertLessEqual(
                    config["targeting_error_mm"],
                    self.tolerance,
                )

    # 4. Marker prediction tests

    def test_home_marker_positions(self):

        predicted = predict_marker_positions(
            0.0,
            0.0,
        )

        np.testing.assert_array_equal(
            predicted,
            MARKERS,
        )

    def test_predicted_marker_positions(self):

        expected = {
            "T1": [
                [-11.766968, -58.834841, -95.990195],
                [0.0, 0.0, -95.990195],
                [-1.961161, -9.805807, -15.990195],
            ],
            "T2": [
                [9.863939, -59.183635, -105.827625],
                [0.0, 0.0, -105.827625],
                [1.643990, -9.863939, -25.827625],
            ],
            "T3": [
                [10.733126, -59.032195, -115.901699],
                [0.0, 0.0, -115.901699],
                [1.788854, -9.838699, -35.901699],
            ],
        }

        for name, markers in expected.items():

            with self.subTest(target=name):

                np.testing.assert_allclose(
                    self.configurations[name]["markers_mri"],
                    markers,
                    atol=1e-6,
                    rtol=0.0,
                )

    def test_marker_geometry_preserved(self):

        expected_distances = np.array([
            60.0,
            np.sqrt(8900.0),
            np.sqrt(6500.0),
        ])

        for name, config in self.configurations.items():

            with self.subTest(configuration=name):

                distances = marker_distances(
                    config["markers_mri"]
                )

                np.testing.assert_allclose(
                    distances,
                    expected_distances,
                    atol=self.tolerance,
                    rtol=0.0,
                )

                self.assertLessEqual(
                    marker_geometry_error(
                        config["markers_mri"]
                    ),
                    self.tolerance,
                )

    def test_marker_on_rotation_axis(self):

        for name, config in self.configurations.items():

            with self.subTest(configuration=name):

                expected = [
                    0.0,
                    0.0,
                    -100.0 + config["translation_mm"],
                ]

                np.testing.assert_allclose(
                    config["markers_mri"][1],
                    expected,
                    atol=self.tolerance,
                    rtol=0.0,
                )

    # 5. Registration tests

    def test_registration_inverse_shaft_pose(self):

        for name, config in self.configurations.items():

            with self.subTest(configuration=name):

                expected = np.linalg.inv(
                    shaft_pose(
                        config["translation_mm"],
                        config["rotation_deg"],
                    )
                )

                recovered = recover_registration(
                    config["markers_mri"]
                )

                np.testing.assert_allclose(
                    recovered,
                    expected,
                    atol=self.tolerance,
                    rtol=0.0,
                )

                self.assertLessEqual(
                    registration_error(
                        config["translation_mm"],
                        config["rotation_deg"],
                        config["markers_mri"],
                    ),
                    self.tolerance,
                )

    def test_registration_maps_markers_to_reference(self):

        for name, config in self.configurations.items():

            with self.subTest(configuration=name):

                recovered_markers = transform_points(
                    config["mri_to_robot_transform"],
                    config["markers_mri"],
                )

                np.testing.assert_allclose(
                    recovered_markers,
                    MARKERS,
                    atol=self.tolerance,
                    rtol=0.0,
                )

    def test_local_target_alignment(self):

        for name in TARGETS:

            with self.subTest(target=name):

                config = self.configurations[name]

                projection = (
                    config["insertion_mm"] / np.sqrt(2.0)
                )

                expected = [
                    0.0,
                    -projection,
                    projection,
                ]

                np.testing.assert_allclose(
                    config["target_current_robot"],
                    expected,
                    atol=self.tolerance,
                    rtol=0.0,
                )

                self.assertLessEqual(
                    config["local_alignment_error_mm"],
                    self.tolerance,
                )

    # 6. Needle trajectory tests

    def test_needle_trajectory_geometry(self):

        for name, config in self.configurations.items():

            with self.subTest(configuration=name):

                trajectory = needle_trajectory(
                    config["translation_mm"],
                    config["rotation_deg"],
                    config["insertion_mm"],
                    num_points=100,
                )

                self.assertEqual(
                    trajectory.shape,
                    (100, 3),
                )

                expected_origin = [
                    0.0,
                    0.0,
                    config["translation_mm"],
                ]

                np.testing.assert_allclose(
                    trajectory[0],
                    expected_origin,
                    atol=self.tolerance,
                    rtol=0.0,
                )

                np.testing.assert_allclose(
                    trajectory[-1],
                    config["needle_tip"],
                    atol=self.tolerance,
                    rtol=0.0,
                )

                segments = np.diff(
                    trajectory,
                    axis=0,
                )

                total_length = np.sum(
                    np.linalg.norm(
                        segments,
                        axis=1,
                    )
                )

                self.assertAlmostEqual(
                    total_length,
                    config["insertion_mm"],
                    places=9,
                )

    def test_invalid_needle_trajectory(self):

        for insertion in [-1.0, np.nan, np.inf]:

            with self.subTest(insertion=insertion):

                with self.assertRaises(ValueError):

                    needle_trajectory(
                        0.0,
                        0.0,
                        insertion,
                    )

        for num_points in [0, 1, 2.5]:

            with self.subTest(num_points=num_points):

                with self.assertRaises(ValueError):

                    needle_trajectory(
                        0.0,
                        0.0,
                        50.0,
                        num_points=num_points,
                    )

    # 7. Complete workflow integration test

    def test_complete_workflow(self):

        self.assertEqual(
            list(self.configurations),
            ["Home", "T1", "T2", "T3"],
        )

        for name, config in self.configurations.items():

            with self.subTest(configuration=name):

                result = validate_configuration(
                    config
                )

                self.assertTrue(
                    result["passed"]
                )

                self.assertTrue(
                    all(result["checks"].values())
                )

        validation = validate_workflow(
            self.configurations
        )

        self.assertEqual(
            validation["total_configurations"],
            4,
        )

        self.assertEqual(
            validation["passed_configurations"],
            4,
        )

        self.assertTrue(
            validation["passed"]
        )


if __name__ == "__main__":
    unittest.main()
