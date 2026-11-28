import unittest

from numpy.testing import assert_allclose

from .forward import forward, shaft_pose
from .examples import KINEMATIC_CASES
from mri_to_robot_transform.registration import MARKERS, transform_points


class ForwardTests(unittest.TestCase):
    def test_expected_tips(self):
        for name, target, joints in KINEMATIC_CASES:
            with self.subTest(case=name):
                assert_allclose(forward(*joints), target, atol=1e-10)

    def test_negative_insertion(self):
        with self.assertRaises(ValueError):
            forward(0, 0, -1)

    def test_markers_move_with_shaft(self):
        moved = transform_points(shaft_pose(5,90), MARKERS)
        assert_allclose(moved, [[60,0,-95],[0,0,-95],[10,0,-15]], atol=1e-10)
