from math import atan2, degrees, sqrt

# Translation and rotation refer to the shaft stages, with insertion held fixed.
KINEMATIC_CASES = [
    ("Translation", (0,-50,55), (5., 0., 50*sqrt(2))),
    ("Rotation", (14,-48,50), (0., degrees(atan2(7,24)), 50*sqrt(2))),
    ("Combined", (-14,-48,45), (-5., -degrees(atan2(7,24)), 50*sqrt(2))),
]
