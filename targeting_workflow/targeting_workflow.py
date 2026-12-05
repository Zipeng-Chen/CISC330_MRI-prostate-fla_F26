
import numpy as np

from mri_to_robot_transform.registration import (
    MARKERS,
    mri_to_robot,
    transform_points,
)

from forward_kinematics.forward import forward, shaft_pose
from inverse_kinematics.inverse import inverse

from workspace.workspace import (
    PROSTATE_CENTER,
    PROSTATE_RADIUS,
    SHAFT_RADIUS,
    RECTAL_WALL_THICKNESS,
    NEEDLE_ANGLE_DEG,
    is_inside_prostate,
    within_joint_limits,
)


# 1. Experimental geometry

TARGETS = {
    "T1": np.array([-10.0, -50.0, 55.0]),
    "T2": np.array([10.0, -60.0, 55.0]),
    "T3": np.array([10.0, -55.0, 40.0]),
}

HOME_SETTINGS = (0.0, 0.0, 0.0)

HOME_TRANSFORM = np.eye(4)

NUMERICAL_TOLERANCE = 1e-9


# 2. Target validation

def validate_target(target):
    """Validate a target in the fixed MRI and robot home frame."""

    target = np.asarray(target, dtype=float)

    if target.shape != (3,):
        raise ValueError("Expected one XYZ target coordinate")

    if not np.isfinite(target).all():
        raise ValueError("Target coordinates must be finite")

    if not is_inside_prostate(target):
        raise ValueError("Target is outside the prostate workspace")

    return target


# 3. Predicted post-motion marker positions

def predict_marker_positions(translation_mm, rotation_deg):
    """Predict M1-M3 positions in the fixed MRI frame."""

    pose = shaft_pose(
        translation_mm,
        rotation_deg,
    )

    return transform_points(pose, MARKERS)


# 4. Marker geometry validation

def marker_distances(markers):
    """Calculate the three pairwise marker distances."""

    markers = np.asarray(markers, dtype=float)

    if markers.shape != (3, 3):
        raise ValueError("Expected three XYZ marker coordinates")

    if not np.isfinite(markers).all():
        raise ValueError("Marker coordinates must be finite")

    return np.array([
        np.linalg.norm(markers[0] - markers[1]),
        np.linalg.norm(markers[0] - markers[2]),
        np.linalg.norm(markers[1] - markers[2]),
    ])


def marker_geometry_error(markers):
    """Calculate the maximum change in pairwise marker distance."""

    reference_distances = marker_distances(MARKERS)

    predicted_distances = marker_distances(markers)

    return float(
        np.max(
            np.abs(predicted_distances - reference_distances)
        )
    )


# 5. MRI-to-current-robot registration

def recover_registration(markers_mri):
    """Recover the MRI-to-current-robot rigid transformation."""

    return mri_to_robot(markers_mri)


def registration_error(
    translation_mm,
    rotation_deg,
    markers_mri,
):
    """Compare recovered registration with the expected transform."""

    expected_transform = np.linalg.inv(
        shaft_pose(
            translation_mm,
            rotation_deg,
        )
    )

    recovered_transform = recover_registration(markers_mri)

    return float(
        np.max(
            np.abs(
                recovered_transform - expected_transform
            )
        )
    )


# 6. Needle trajectory

def needle_trajectory(
    translation_mm,
    rotation_deg,
    insertion_mm,
    num_points=100,
):
    """Generate points along the ideal straight needle trajectory."""

    if not np.isfinite(insertion_mm) or insertion_mm < 0:
        raise ValueError(
            "Insertion must be finite and nonnegative"
        )

    if (
        not isinstance(num_points, (int, np.integer))
        or num_points < 2
    ):
        raise ValueError("At least two trajectory points are required")

    pose = shaft_pose(
        translation_mm,
        rotation_deg,
    )

    depths = np.linspace(
        0.0,
        insertion_mm,
        num_points,
    )

    angle = np.deg2rad(NEEDLE_ANGLE_DEG)

    local_points = np.column_stack([
        np.zeros_like(depths),
        -depths * np.sin(angle),
        depths * np.cos(angle),
    ])

    return transform_points(pose, local_points)


# 7. Home configuration

def home_configuration():
    """Construct the initial robot configuration."""

    translation_mm, rotation_deg, insertion_mm = HOME_SETTINGS

    pose = shaft_pose(
        translation_mm,
        rotation_deg,
    )

    markers_mri = predict_marker_positions(
        translation_mm,
        rotation_deg,
    )

    tip = forward(
        translation_mm,
        rotation_deg,
        insertion_mm,
    )

    recovered_transform = recover_registration(
        markers_mri
    )

    return {
        "name": "Home",
        "target": None,
        "translation_mm": translation_mm,
        "rotation_deg": rotation_deg,
        "insertion_mm": insertion_mm,
        "shaft_pose": pose,
        "markers_mri": markers_mri,
        "needle_tip": tip,
        "needle_trajectory": needle_trajectory(
            translation_mm,
            rotation_deg,
            insertion_mm,
        ),
        "mri_to_robot_transform": recovered_transform,
        "marker_geometry_error_mm": marker_geometry_error(
            markers_mri
        ),
        "registration_error": registration_error(
            translation_mm,
            rotation_deg,
            markers_mri,
        ),
    }


# 8. Target-specific configuration

def calculate_target_configuration(name, target):
    """Calculate the ideal robot configuration for a lesion target."""

    target = validate_target(target)

    translation_mm, rotation_deg, insertion_mm = inverse(
        target
    )

    settings = (
        translation_mm,
        rotation_deg,
        insertion_mm,
    )

    pose = shaft_pose(
        translation_mm,
        rotation_deg,
    )

    markers_mri = predict_marker_positions(
        translation_mm,
        rotation_deg,
    )

    tip = forward(
        translation_mm,
        rotation_deg,
        insertion_mm,
    )

    targeting_error_mm = float(
        np.linalg.norm(tip - target)
    )

    recovered_transform = recover_registration(
        markers_mri
    )

    target_current_robot = transform_points(
        recovered_transform,
        target,
    )

    expected_local_tip = np.array([
        0.0,
        -insertion_mm / np.sqrt(2.0),
        insertion_mm / np.sqrt(2.0),
    ])

    local_alignment_error_mm = float(
        np.linalg.norm(
            target_current_robot - expected_local_tip
        )
    )

    return {
        "name": name,
        "target": target.copy(),
        "translation_mm": float(translation_mm),
        "rotation_deg": float(rotation_deg),
        "insertion_mm": float(insertion_mm),
        "shaft_pose": pose,
        "markers_mri": markers_mri,
        "needle_tip": tip,
        "needle_trajectory": needle_trajectory(
            translation_mm,
            rotation_deg,
            insertion_mm,
        ),
        "targeting_error_mm": targeting_error_mm,
        "inside_workspace": bool(
            is_inside_prostate(target)
        ),
        "within_joint_limits": bool(
            within_joint_limits(settings)
        ),
        "mri_to_robot_transform": recovered_transform,
        "target_current_robot": target_current_robot,
        "expected_local_tip": expected_local_tip,
        "local_alignment_error_mm": local_alignment_error_mm,
        "marker_geometry_error_mm": marker_geometry_error(
            markers_mri
        ),
        "registration_error": registration_error(
            translation_mm,
            rotation_deg,
            markers_mri,
        ),
    }


# 9. Complete targeting workflow

def calculate_all_configurations():
    """Calculate the home and three lesion configurations."""

    configurations = {
        "Home": home_configuration(),
    }

    for name, target in TARGETS.items():
        configurations[name] = calculate_target_configuration(
            name,
            target,
        )

    return configurations


# 10. Configuration validation

def validate_configuration(
    configuration,
    tolerance=NUMERICAL_TOLERANCE,
):
    """Validate registration, marker geometry and target alignment."""

    if not np.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("Tolerance must be finite and positive")

    trajectory_endpoint_error_mm = float(
        np.linalg.norm(
            configuration["needle_trajectory"][-1]
            - configuration["needle_tip"]
        )
    )

    checks = {
        "marker_geometry_preserved": (
            configuration["marker_geometry_error_mm"]
            <= tolerance
        ),
        "registration_recovered": (
            configuration["registration_error"]
            <= tolerance
        ),
        "trajectory_endpoint_correct": (
            trajectory_endpoint_error_mm
            <= tolerance
        ),
    }

    if configuration["target"] is None:

        checks["home_transform_identity"] = bool(
            np.allclose(
                configuration["mri_to_robot_transform"],
                HOME_TRANSFORM,
                atol=tolerance,
                rtol=0.0,
            )
        )

        checks["needle_retracted"] = bool(
            configuration["insertion_mm"] == 0.0
        )

    else:

        checks["inside_workspace"] = configuration[
            "inside_workspace"
        ]

        checks["within_joint_limits"] = configuration[
            "within_joint_limits"
        ]

        checks["target_reached"] = (
            configuration["targeting_error_mm"]
            <= tolerance
        )

        checks["local_target_alignment"] = (
            configuration["local_alignment_error_mm"]
            <= tolerance
        )

    return {
        "name": configuration["name"],
        "checks": checks,
        "trajectory_endpoint_error_mm": (
            trajectory_endpoint_error_mm
        ),
        "passed": all(checks.values()),
    }


def validate_workflow(
    configurations=None,
    tolerance=NUMERICAL_TOLERANCE,
):
    """Validate the complete home and lesion targeting workflow."""

    if configurations is None:
        configurations = calculate_all_configurations()

    results = {}

    for name, configuration in configurations.items():

        results[name] = validate_configuration(
            configuration,
            tolerance=tolerance,
        )

    return {
        "total_configurations": len(results),
        "passed_configurations": sum(
            result["passed"]
            for result in results.values()
        ),
        "results": results,
        "passed": all(
            result["passed"]
            for result in results.values()
        ),
    }
