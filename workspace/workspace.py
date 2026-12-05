
import numpy as np

from inverse_kinematics.inverse import inverse
from forward_kinematics.forward import forward


PROSTATE_RADIUS = 30.0
SHAFT_RADIUS = 15.0
RECTAL_WALL_THICKNESS = 10.0
NEEDLE_ANGLE_DEG = 45.0

RADIAL_DISTANCE = (
    SHAFT_RADIUS + RECTAL_WALL_THICKNESS + PROSTATE_RADIUS
)

PROSTATE_CENTER = np.array([0.0, -RADIAL_DISTANCE, 50.0])


def joint_limits():
    """Calculate the required joint limits for prostate coverage."""
    radius = PROSTATE_RADIUS
    distance = RADIAL_DISTANCE
    alpha = np.deg2rad(NEEDLE_ANGLE_DEG)

    # Longitudinal translation limits
    center_translation = (
        PROSTATE_CENTER[2] - distance / np.tan(alpha)
    )
    translation_variation = radius / np.sin(alpha)

    t_min = center_translation - translation_variation
    t_max = center_translation + translation_variation

    # Axial rotation limits
    theta_max = np.rad2deg(np.arcsin(radius / distance))

    # Needle insertion limits
    d_min = (distance - radius) / np.sin(alpha)
    d_max = (distance + radius) / np.sin(alpha)

    return np.array([
        [t_min, t_max],
        [-theta_max, theta_max],
        [d_min, d_max]
    ])


def is_inside_prostate(target, tolerance=1e-9):
    """Check whether a target lies inside the spherical prostate."""
    target = np.asarray(target, dtype=float)

    if target.shape != (3,) or not np.isfinite(target).all():
        raise ValueError("Expected one finite xyz target")

    distance = np.linalg.norm(target - PROSTATE_CENTER)

    return bool(distance <= PROSTATE_RADIUS + tolerance)


def within_joint_limits(settings, tolerance=1e-9):
    """Check whether joint settings satisfy the workspace limits."""
    settings = np.asarray(settings, dtype=float)

    if settings.shape != (3,) or not np.isfinite(settings).all():
        raise ValueError("Expected three finite joint settings")

    limits = joint_limits()

    return bool(
        np.all(settings >= limits[:, 0] - tolerance)
        and np.all(settings <= limits[:, 1] + tolerance)
    )


def sample_prostate(n=10000, seed=42):
    """Generate uniformly distributed targets inside the prostate."""
    if n <= 0:
        raise ValueError("Number of samples must be positive")

    rng = np.random.default_rng(seed)

    directions = rng.normal(size=(n, 3))
    directions /= np.linalg.norm(
        directions, axis=1, keepdims=True
    )

    radii = PROSTATE_RADIUS * rng.random(n) ** (1.0 / 3.0)

    return PROSTATE_CENTER + directions * radii[:, None]


def validate_workspace(targets):
    """Validate joint limits and forward/inverse kinematics."""
    targets = np.asarray(targets, dtype=float)

    if (
        targets.ndim != 2
        or targets.shape[1] != 3
        or len(targets) == 0
        or not np.isfinite(targets).all()
    ):
        raise ValueError("Expected a nonempty array of xyz targets")

    reachable = 0
    errors = []

    for target in targets:
        if not is_inside_prostate(target):
            raise ValueError("Target lies outside the prostate")

        settings = inverse(target)

        if within_joint_limits(settings):
            reachable += 1

        reconstructed = forward(*settings)
        error = np.linalg.norm(reconstructed - target)
        errors.append(error)

    return {
        "total_targets": len(targets),
        "reachable_targets": reachable,
        "coverage_percent": 100.0 * reachable / len(targets),
        "max_error_mm": float(np.max(errors)),
        "mean_error_mm": float(np.mean(errors))
    }
