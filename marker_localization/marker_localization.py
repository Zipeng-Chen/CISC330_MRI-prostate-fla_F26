from itertools import product
import numpy as np

from mri_to_robot_transform.registration import MARKERS


AXES = ("X", "Y", "Z")
NUM_MARKERS = 3
MARKER_DIAMETER_MM = 5.0
SAMPLE_SPACING_MM = 1.0


def load_mri_data(csv_path):
    """Load MRI projection signals from a CSV file."""

    data = np.genfromtxt(
        csv_path,
        delimiter=",",
        names=True,
        dtype=float,
        encoding="utf-8-sig"
    )

    required_columns = ("position_mm", "X", "Y", "Z")

    if data.dtype.names != required_columns:
        raise ValueError("Unexpected CSV column names")

    positions = data["position_mm"]

    signals = np.column_stack([
        data["X"],
        data["Y"],
        data["Z"]
    ])

    if len(positions) != 250:
        raise ValueError("Expected 250 spatial samples")

    if not np.isfinite(positions).all():
        raise ValueError("Positions must be finite")

    if not np.isfinite(signals).all():
        raise ValueError("Signal intensities must be finite")

    if not np.allclose(np.diff(positions), SAMPLE_SPACING_MM):
        raise ValueError("Expected 1 mm sample spacing")

    if np.any(signals < 0) or np.any(signals > 1):
        raise ValueError("Expected normalized signal intensities")

    return positions, signals


def smooth_signal(signal):
    """Reduce signal noise using a weighted moving average."""

    signal = np.asarray(signal, dtype=float)

    kernel = np.array([1.0, 2.0, 1.0]) / 4.0

    padded = np.pad(signal, (1, 1), mode="edge")

    return np.convolve(padded, kernel, mode="valid")


def estimate_peak_center(positions, signal, index):
    """Estimate a sub-sample peak centre using quadratic interpolation."""

    if index == 0 or index == len(signal) - 1:
        return float(positions[index])

    left = signal[index - 1]
    center = signal[index]
    right = signal[index + 1]

    denominator = left - 2.0 * center + right

    if abs(denominator) < 1e-12:
        return float(positions[index])

    offset = 0.5 * (left - right) / denominator

    offset = np.clip(offset, -0.5, 0.5)

    spacing = positions[index + 1] - positions[index]

    return float(positions[index] + offset * spacing)


def detect_peaks(
    positions,
    signal,
    min_height=0.12,
    min_separation_mm=4.0
):
    """Detect significant MRI projection peaks without SciPy."""

    positions = np.asarray(positions, dtype=float)
    signal = np.asarray(signal, dtype=float)

    if positions.ndim != 1 or signal.ndim != 1:
        raise ValueError("Expected one-dimensional arrays")

    if len(positions) != len(signal) or len(signal) < 3:
        raise ValueError("Invalid signal dimensions")

    smoothed = smooth_signal(signal)

    baseline = np.median(smoothed)

    mad = np.median(np.abs(smoothed - baseline))

    noise_sigma = 1.4826 * mad

    threshold = max(
        min_height,
        baseline + 4.0 * noise_sigma
    )

    candidates = []

    for i in range(1, len(smoothed) - 1):

        if (
            smoothed[i] >= threshold
            and smoothed[i] > smoothed[i - 1]
            and smoothed[i] >= smoothed[i + 1]
        ):
            candidates.append(i)

    # Examine stronger peaks first.
    candidates.sort(
        key=lambda i: smoothed[i],
        reverse=True
    )

    selected = []

    for index in candidates:

        sufficiently_separated = all(
            abs(positions[index] - positions[other])
            >= min_separation_mm
            for other in selected
        )

        if sufficiently_separated:
            selected.append(index)

    selected.sort()

    centers = [
        estimate_peak_center(positions, smoothed, index)
        for index in selected
    ]

    return np.asarray(centers, dtype=float)


def detect_projection_peaks(positions, signals):
    """Detect marker projection peaks independently along X, Y and Z."""

    return {
        axis: detect_peaks(positions, signals[:, i])
        for i, axis in enumerate(AXES)
    }



def marker_distances(markers):
    """Calculate the three pairwise marker distances."""

    markers = np.asarray(markers, dtype=float)

    return np.array([
        np.linalg.norm(markers[0] - markers[1]),
        np.linalg.norm(markers[0] - markers[2]),
        np.linalg.norm(markers[1] - markers[2])
    ])


def axis_assignments(peaks):
    """Generate possible marker assignments along one axis.

    Repeated coordinates are permitted to account for
    overlapping marker projections.
    """

    peaks = np.asarray(peaks, dtype=float)

    if len(peaks) == 0:
        raise ValueError("No marker peaks detected")

    if len(peaks) > NUM_MARKERS:
        raise ValueError("Too many candidate marker peaks")

    assignments = []

    for assignment in product(peaks, repeat=NUM_MARKERS):

        # Require every detected peak to be represented.
        if len(set(assignment)) == len(peaks):
            assignments.append(assignment)

    return assignments


def associate_markers(peaks):
    """Associate projection peaks using rigid marker geometry."""

    reference_distances = marker_distances(MARKERS)

    x_assignments = axis_assignments(peaks["X"])
    y_assignments = axis_assignments(peaks["Y"])
    z_assignments = axis_assignments(peaks["Z"])

    candidates = []

    for x, y, z in product(
        x_assignments,
        y_assignments,
        z_assignments
    ):

        markers = np.column_stack((x, y, z))

        distances = marker_distances(markers)

        residuals = distances - reference_distances

        error = np.sqrt(np.mean(residuals ** 2))

        candidates.append((float(error), markers))

    candidates.sort(key=lambda candidate: candidate[0])

    best_error, best_markers = candidates[0]

    return {
        "markers": best_markers,
        "geometry_error_mm": best_error,
        "candidate_count": len(candidates),
        "candidates": candidates
    }


def localize_markers(csv_path):
    """Execute the complete MRI marker localization pipeline."""

    positions, signals = load_mri_data(csv_path)

    peaks = detect_projection_peaks(positions, signals)

    result = associate_markers(peaks)

    result["peaks"] = peaks

    return result


def orientation_error(markers, approximate_rotation):
    """Calculate consistency with an approximate robot orientation.

    Relative marker displacement vectors are used so that
    the calculation is independent of robot translation.
    """

    expected = MARKERS @ approximate_rotation.T

    pairs = [(0, 1), (0, 2), (1, 2)]

    errors = []

    for i, j in pairs:

        measured_vector = markers[j] - markers[i]

        expected_vector = expected[j] - expected[i]

        measured_unit = (
            measured_vector / np.linalg.norm(measured_vector)
        )

        expected_unit = (
            expected_vector / np.linalg.norm(expected_vector)
        )

        cosine = np.clip(
            np.dot(measured_unit, expected_unit),
            -1.0,
            1.0
        )

        angle = np.rad2deg(np.arccos(cosine))

        errors.append(angle)

    return float(np.sqrt(np.mean(np.square(errors))))


def resolve_ambiguity(
    result,
    approximate_rotation,
    geometry_tolerance_mm=2.0
):
    """Resolve marker ambiguity using an approximate orientation.

    Only geometrically plausible configurations are considered.
    """

    minimum_error = result["geometry_error_mm"]

    plausible = []

    for geometry_error, markers in result["candidates"]:

        if geometry_error <= minimum_error + geometry_tolerance_mm:

            angular_error = orientation_error(
                markers,
                approximate_rotation
            )

            plausible.append((
                angular_error,
                geometry_error,
                markers
            ))

    plausible.sort(key=lambda item: (item[0], item[1]))

    angular_error, geometry_error, markers = plausible[0]

    return {
        "markers": markers,
        "geometry_error_mm": geometry_error,
        "orientation_error_deg": angular_error,
        "plausible_candidate_count": len(plausible)
    }