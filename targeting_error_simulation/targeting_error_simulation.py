
import numpy as np

from mri_to_robot_transform.registration import (
    MARKERS,
    mri_to_robot,
    transform_points
)

from workspace.workspace import (
    PROSTATE_CENTER,
    PROSTATE_RADIUS
)

from maximum_targeting_error.maximum_targeting_error import (
    maximum_tre
)


# Simulation parameters

DEFAULT_TRIALS = 10000
DEFAULT_SEED = 42

DEFAULT_GRID_SPACING_MM = 1.0
DEFAULT_SIGMA_STEP_MM = 0.1
DEFAULT_MAX_SIGMA_MM = 5.0
DEFAULT_REFINEMENT_STEP_MM = 0.01

TRE_PERCENTILE = 95.0
MAX_TRE_MM = maximum_tre()


# 1. Analytical marker geometry

def marker_geometry():
    """Calculate the principal axes of the marker configuration."""

    centroid = MARKERS.mean(axis=0)

    centered = MARKERS - centroid

    scatter = centered.T @ centered

    eigenvalues, axes = np.linalg.eigh(scatter)

    denominators = np.trace(scatter) - eigenvalues

    if np.any(denominators <= 0):
        raise ValueError("Invalid marker geometry")

    return centroid, axes, denominators


def error_amplification(targets):
    """Estimate the small-noise RMS TRE amplification.

    RMS TRE is approximately sigma multiplied by the
    amplification factor at the target position.
    """

    targets = np.asarray(targets, dtype=float)

    if targets.ndim == 0 or targets.shape[-1] != 3:
        raise ValueError("Expected XYZ target coordinates")

    if not np.isfinite(targets).all():
        raise ValueError("Target coordinates must be finite")

    centroid, axes, denominators = marker_geometry()

    relative = targets - centroid

    projections = relative @ axes

    squared_distance = np.sum(
        relative ** 2,
        axis=-1,
        keepdims=True
    )

    perpendicular_squared = np.maximum(
        squared_distance - projections ** 2,
        0.0
    )

    amplification_squared = (
        3.0 / len(MARKERS)
        + np.sum(
            perpendicular_squared / denominators,
            axis=-1
        )
    )

    return np.sqrt(amplification_squared)


# 2. Prostate workspace sampling

def sample_workspace(step_mm=DEFAULT_GRID_SPACING_MM):
    """Generate Cartesian grid points inside the prostate."""

    if not np.isfinite(step_mm) or step_mm <= 0:
        raise ValueError("Grid spacing must be positive")

    coordinates = np.arange(
        -PROSTATE_RADIUS,
        PROSTATE_RADIUS + step_mm / 2,
        step_mm
    )

    x, y, z = np.meshgrid(
        coordinates,
        coordinates,
        coordinates,
        indexing="ij"
    )

    offsets = np.column_stack((
        x.ravel(),
        y.ravel(),
        z.ravel()
    ))

    inside = (
        np.linalg.norm(offsets, axis=1)
        <= PROSTATE_RADIUS + 1e-9
    )

    return offsets[inside] + PROSTATE_CENTER


def is_inside_workspace(target, tolerance=1e-9):
    """Check whether a target lies inside the prostate."""

    target = np.asarray(target, dtype=float)

    if target.shape != (3,):
        return False

    if not np.isfinite(target).all():
        return False

    distance = np.linalg.norm(
        target - PROSTATE_CENTER
    )

    return bool(
        distance <= PROSTATE_RADIUS + tolerance
    )


# 3. Best and worst target locations

def refine_target(
    initial_target,
    maximize=False,
    initial_step_mm=1.0,
    tolerance_mm=0.001
):
    """Refine a workspace extremum using local grid search.

    Candidate positions outside the sphere are projected
    onto the prostate boundary.
    """

    if (
        not np.isfinite(initial_step_mm)
        or initial_step_mm <= 0
    ):
        raise ValueError("Initial step must be positive")

    if (
        not np.isfinite(tolerance_mm)
        or tolerance_mm <= 0
    ):
        raise ValueError("Tolerance must be positive")

    target = np.asarray(
        initial_target,
        dtype=float
    ).copy()

    if not is_inside_workspace(target):
        raise ValueError("Initial target is outside workspace")

    directions = np.array([
        [x, y, z]
        for x in (-1.0, 0.0, 1.0)
        for y in (-1.0, 0.0, 1.0)
        for z in (-1.0, 0.0, 1.0)
        if (x, y, z) != (0.0, 0.0, 0.0)
    ])

    directions /= np.linalg.norm(
        directions,
        axis=1,
        keepdims=True
    )

    step = float(initial_step_mm)

    current_value = float(
        error_amplification(target)
    )

    while step >= tolerance_mm:

        candidates = target + step * directions

        offsets = candidates - PROSTATE_CENTER

        distances = np.linalg.norm(
            offsets,
            axis=1
        )

        outside = distances > PROSTATE_RADIUS

        offsets[outside] *= (
            PROSTATE_RADIUS
            / distances[outside, None]
        )

        candidates = offsets + PROSTATE_CENTER

        values = error_amplification(candidates)

        if maximize:
            index = np.argmax(values)
            improved = (
                values[index] > current_value + 1e-12
            )
        else:
            index = np.argmin(values)
            improved = (
                values[index] < current_value - 1e-12
            )

        if improved:

            target = candidates[index]

            current_value = float(values[index])

        else:

            step /= 2.0

    return target, current_value


def find_best_worst_targets(
    step_mm=DEFAULT_GRID_SPACING_MM,
    refine=True
):
    """Find approximate minimum and maximum RMS TRE targets."""

    targets = sample_workspace(step_mm)

    amplification = error_amplification(targets)

    best_index = np.argmin(amplification)

    worst_index = np.argmax(amplification)

    best_target = targets[best_index]

    worst_target = targets[worst_index]

    best_amplification = float(
        amplification[best_index]
    )

    worst_amplification = float(
        amplification[worst_index]
    )

    if refine:

        best_target, best_amplification = refine_target(
            best_target,
            maximize=False,
            initial_step_mm=step_mm
        )

        worst_target, worst_amplification = refine_target(
            worst_target,
            maximize=True,
            initial_step_mm=step_mm
        )

    return {
        "best_target": best_target,
        "worst_target": worst_target,
        "best_amplification": best_amplification,
        "worst_amplification": worst_amplification,
        "total_targets": len(targets),
        "grid_spacing_mm": step_mm,
        "refined": refine
    }


# 4. Gaussian marker localization noise

def generate_standard_noise(
    trials=DEFAULT_TRIALS,
    seed=DEFAULT_SEED
):
    """Generate independent standard Gaussian marker errors."""

    if (
        not isinstance(trials, (int, np.integer))
        or trials <= 0
    ):
        raise ValueError("Number of trials must be positive")

    rng = np.random.default_rng(seed)

    return rng.normal(
        loc=0.0,
        scale=1.0,
        size=(trials, len(MARKERS), 3)
    )


# 5. Monte Carlo TRE simulation

def simulate_tre(
    targets,
    sigma_mm,
    trials=DEFAULT_TRIALS,
    seed=DEFAULT_SEED,
    standard_noise=None
):
    """Propagate Gaussian marker noise through rigid registration.

    The true MRI and robot home frames are assumed coincident.

    Each trial estimates an MRI-to-robot transformation
    using the noisy marker coordinates.

    TRE is the Euclidean distance between the transformed
    target and its true robot-frame position.

    Returns an array of shape (trials, number_of_targets).
    """

    if not np.isfinite(sigma_mm) or sigma_mm < 0:
        raise ValueError("Sigma must be finite and nonnegative")

    targets = np.asarray(targets, dtype=float)

    if targets.ndim == 1:
        targets = targets.reshape(1, 3)

    if targets.ndim != 2 or targets.shape[1] != 3:
        raise ValueError("Expected an array of XYZ targets")

    if not np.isfinite(targets).all():
        raise ValueError("Target coordinates must be finite")

    if not all(
        is_inside_workspace(target)
        for target in targets
    ):
        raise ValueError("Target is outside the prostate")

    if standard_noise is None:

        standard_noise = generate_standard_noise(
            trials,
            seed
        )

    else:

        standard_noise = np.asarray(
            standard_noise,
            dtype=float
        )

        if standard_noise.shape != (
            trials,
            len(MARKERS),
            3
        ):
            raise ValueError("Invalid Gaussian noise dimensions")

        if not np.isfinite(standard_noise).all():
            raise ValueError("Noise values must be finite")

    errors = np.zeros(
        (trials, len(targets)),
        dtype=float
    )

    for trial in range(trials):

        noisy_markers = (
            MARKERS
            + sigma_mm * standard_noise[trial]
        )

        estimated_transform = mri_to_robot(
            noisy_markers
        )

        estimated_targets = transform_points(
            estimated_transform,
            targets
        )

        errors[trial] = np.linalg.norm(
            estimated_targets - targets,
            axis=1
        )

    return errors


# 6. Statistical TRE evaluation

def tre_statistics(errors):
    """Calculate TRE statistics for each target."""

    errors = np.asarray(errors, dtype=float)

    if errors.ndim == 1:
        errors = errors.reshape(-1, 1)

    if errors.ndim != 2 or errors.shape[0] == 0:
        raise ValueError("Invalid TRE array")

    if not np.isfinite(errors).all():
        raise ValueError("TRE values must be finite")

    if np.any(errors < 0):
        raise ValueError("TRE values must be nonnegative")

    return {
        "mean_mm": np.mean(errors, axis=0),

        "rms_mm": np.sqrt(
            np.mean(errors ** 2, axis=0)
        ),

        "std_mm": np.std(errors, axis=0),

        "p95_mm": np.percentile(
            errors,
            TRE_PERCENTILE,
            axis=0
        ),

        "max_mm": np.max(errors, axis=0),

        "success_percent": (
            100.0 * np.mean(
                errors <= MAX_TRE_MM,
                axis=0
            )
        )
    }


def evaluate_sigma(
    targets,
    sigma_mm,
    trials=DEFAULT_TRIALS,
    seed=DEFAULT_SEED,
    standard_noise=None
):
    """Evaluate TRE statistics at a specified noise level."""

    errors = simulate_tre(
        targets,
        sigma_mm,
        trials=trials,
        seed=seed,
        standard_noise=standard_noise
    )

    statistics = tre_statistics(errors)

    return {
        "sigma_mm": float(sigma_mm),

        "rms_mle_mm": float(
            np.sqrt(3.0) * sigma_mm
        ),

        **statistics
    }


# 7. Progressive Gaussian error sweep

def sigma_sweep(
    best_target,
    worst_target,
    max_sigma_mm=DEFAULT_MAX_SIGMA_MM,
    step_mm=DEFAULT_SIGMA_STEP_MM,
    trials=DEFAULT_TRIALS,
    seed=DEFAULT_SEED
):
    """Progressively increase sigma and evaluate both targets.

    The same standard Gaussian samples are reused at each
    noise level to reduce Monte Carlo comparison variability.
    """

    if not np.isfinite(max_sigma_mm) or max_sigma_mm <= 0:
        raise ValueError("Maximum sigma must be positive")

    if not np.isfinite(step_mm) or step_mm <= 0:
        raise ValueError("Sigma step must be positive")

    targets = np.array([
        best_target,
        worst_target
    ])

    standard_noise = generate_standard_noise(
        trials,
        seed
    )

    sigma_values = np.arange(
        0.0,
        max_sigma_mm,
        step_mm
    )

    sigma_values = np.append(
        sigma_values,
        max_sigma_mm
    )

    results = []

    for sigma_mm in sigma_values:

        result = evaluate_sigma(
            targets,
            sigma_mm,
            trials=trials,
            seed=seed,
            standard_noise=standard_noise
        )

        results.append(result)

    return results


# 8. Maximum tolerable marker localization uncertainty

def find_maximum_sigma(
    sweep_results,
    target_index
):
    """Find the last passing sigma before the first failure.

    Acceptance criterion:
    95th-percentile TRE <= maximum allowable TRE.
    """

    if target_index not in (0, 1):
        raise ValueError("Target index must be 0 or 1")

    if not sweep_results:
        raise ValueError("Sweep results must not be empty")

    last_passing = None

    first_failing = None

    for result in sweep_results:

        p95 = result["p95_mm"][target_index]

        if p95 <= MAX_TRE_MM:

            last_passing = result

        else:

            first_failing = result

            break

    return {
        "last_passing": last_passing,
        "first_failing": first_failing,
        "threshold_found": first_failing is not None
    }


def refine_maximum_sigma(
    best_target,
    worst_target,
    sweep_results,
    target_index,
    step_mm=DEFAULT_REFINEMENT_STEP_MM,
    trials=DEFAULT_TRIALS,
    seed=DEFAULT_SEED
):
    """Refine the maximum tolerable sigma near the crossing."""

    if not np.isfinite(step_mm) or step_mm <= 0:
        raise ValueError("Refinement step must be positive")

    crossing = find_maximum_sigma(
        sweep_results,
        target_index
    )

    lower = crossing["last_passing"]

    upper = crossing["first_failing"]

    if lower is None:
        raise ValueError("No passing sigma was identified")

    if upper is None:
        raise ValueError(
            "TRE threshold was not reached; extend sigma sweep"
        )

    targets = np.array([
        best_target,
        worst_target
    ])

    standard_noise = generate_standard_noise(
        trials,
        seed
    )

    lower_sigma = lower["sigma_mm"]

    upper_sigma = upper["sigma_mm"]

    sigma_values = np.arange(
        lower_sigma + step_mm,
        upper_sigma,
        step_mm
    )

    sigma_values = np.append(
        sigma_values,
        upper_sigma
    )

    last_passing = lower

    first_failing = upper

    for sigma_mm in sigma_values:

        result = evaluate_sigma(
            targets,
            sigma_mm,
            trials=trials,
            seed=seed,
            standard_noise=standard_noise
        )

        if result["p95_mm"][target_index] <= MAX_TRE_MM:

            last_passing = result

        else:

            first_failing = result

            break

    maximum_sigma = last_passing["sigma_mm"]

    return {
        "target_index": target_index,

        "maximum_sigma_mm": maximum_sigma,

        "maximum_rms_mle_mm": (
            np.sqrt(3.0) * maximum_sigma
        ),

        "p95_tre_mm": float(
            last_passing["p95_mm"][target_index]
        ),

        "first_failing_sigma_mm": (
            first_failing["sigma_mm"]
        ),

        "first_failing_p95_mm": float(
            first_failing["p95_mm"][target_index]
        ),

        "success_percent": float(
            last_passing["success_percent"][target_index]
        ),

        "statistics": last_passing
    }
