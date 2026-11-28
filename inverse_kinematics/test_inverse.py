import unittest

from numpy.testing import assert_allclose

from .inverse import inverse
from forward_kinematics.forward import forward
from forward_kinematics.examples import KINEMATIC_CASES


class InverseTests(unittest.TestCase):
    def test_three_kinematic_cases(self):
        for name, target, prediction in KINEMATIC_CASES:
            with self.subTest(case=name):
                assert_allclose(inverse(target), prediction, atol=1e-10)
                assert_allclose(forward(*inverse(target)), target, atol=1e-10)

    def test_on_axis(self):
        assert_allclose(inverse([0,0,12]), (12,0,0))
