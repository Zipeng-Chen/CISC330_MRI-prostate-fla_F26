import numpy as np

from mri_to_robot_transform.registration import transform_points


def shaft_pose(translation_mm, rotation_deg):
    """Map current end-effector coordinates into the fixed robot home frame."""
    if not np.isfinite([translation_mm, rotation_deg]).all():
        raise ValueError("Shaft settings must be finite")
    angle = np.deg2rad(rotation_deg)
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, -s, 0., 0.], [s, c, 0., 0.],
                     [0., 0., 1., translation_mm], [0., 0., 0., 1.]])


def forward(translation_mm, rotation_deg, insertion_mm):
    """Return the ideal tip in fixed home coordinates."""
    if not np.isfinite(insertion_mm) or insertion_mm < 0:
        raise ValueError("Insertion must be a nonnegative length")
    projection = insertion_mm / np.sqrt(2.)
    return transform_points(shaft_pose(translation_mm, rotation_deg),
                            [0., -projection, projection])
