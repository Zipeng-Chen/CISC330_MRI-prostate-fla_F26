import numpy as np


def inverse(target_home):
    """Return (translation_mm, rotation_deg, insertion_mm) for the ideal robot."""
    target = np.asarray(target_home, dtype=float)
    if target.shape != (3,) or not np.isfinite(target).all():
        raise ValueError("Expected one finite xyz target in the fixed home frame")
    x, y, z = target
    radius = np.hypot(x, y)
    angle = np.rad2deg(np.arctan2(x, -y)) if radius else 0.
    return z - radius, angle, np.sqrt(2.) * radius
