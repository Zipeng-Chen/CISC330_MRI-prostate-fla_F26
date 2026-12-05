import matplotlib.pyplot as plt
import numpy as np

from mri_to_robot_transform.registration import MARKERS
from pathlib import Path

from marker_localization.marker_localization import (
    load_mri_data,
    smooth_signal,
    localize_markers,
    resolve_ambiguity
)

def rotation_x(angle_deg):
    """Return a right-handed rotation about the X-axis."""

    angle = np.deg2rad(angle_deg)
    c, s = np.cos(angle), np.sin(angle)

    return np.array([
        [1.0, 0.0, 0.0],
        [0.0, c, -s],
        [0.0, s, c]
    ])


def rotation_y(angle_deg):
    """Return a right-handed rotation about the Y-axis."""

    angle = np.deg2rad(angle_deg)
    c, s = np.cos(angle), np.sin(angle)

    return np.array([
        [c, 0.0, s],
        [0.0, 1.0, 0.0],
        [-s, 0.0, c]
    ])


def rotation_z(angle_deg):
    """Return a right-handed rotation about the Z-axis."""

    angle = np.deg2rad(angle_deg)
    c, s = np.cos(angle), np.sin(angle)

    return np.array([
        [c, -s, 0.0],
        [s, c, 0.0],
        [0.0, 0.0, 1.0]
    ])


def predicted_marker_positions():
    """Precompute ground-truth marker positions for validation."""

    rotations = {
        "Case-1-ideal_home.csv": np.eye(3),

        "Case-2-rx30.csv":
            rotation_x(30),

        "Case-3-rx30_ry30.csv":
            rotation_y(30) @ rotation_x(30),

        "Case-4-rx30_rz15.csv":
            rotation_z(15) @ rotation_x(30)
    }

    return {
        filename: MARKERS @ rotation.T
        for filename, rotation in rotations.items()
    }

def approximate_orientations():
    """Provide approximate robot orientation priors for testing."""

    return {
        "Case-1-ideal_home.csv":
            np.eye(3),

        "Case-2-rx30.csv":
            rotation_x(25),

        "Case-3-rx30_ry30.csv":
            rotation_y(25) @ rotation_x(25),

        "Case-4-rx30_rz15.csv":
            rotation_z(10) @ rotation_x(25)
    }



def plot_projection_signals(
    csv_path,
    peaks,
    expected,
    output_path
):
    """Plot MRI signals, detected peaks and predicted positions."""

    positions, signals = load_mri_data(csv_path)

    fig, axes = plt.subplots(
        3, 1,
        figsize=(12, 9),
        sharex=True
    )

    for i, axis in enumerate(("X", "Y", "Z")):

        ax = axes[i]

        ax.plot(
            positions,
            signals[:, i],
            color="gray",
            alpha=0.5,
            label="Original signal"
        )

        ax.plot(
            positions,
            smooth_signal(signals[:, i]),
            color="blue",
            linewidth=1.5,
            label="Smoothed signal"
        )

        for j, peak in enumerate(peaks[axis]):

            ax.axvline(
                peak,
                color="red",
                linestyle="--",
                label="Detected peak" if j == 0 else None
            )

        for j, coordinate in enumerate(expected[:, i]):

            ax.axvline(
                coordinate,
                color="green",
                linestyle=":",
                linewidth=1.5,
                label="Predicted position" if j == 0 else None
            )

        ax.set_title(f"{axis}-axis projection")

        ax.set_ylabel("Normalized intensity")

        ax.set_ylim(0, 1.05)

        ax.grid(alpha=0.2)

        ax.legend(loc="upper right")

    axes[-1].set_xlabel("Position (mm)")

    fig.suptitle(
        f"MRI Marker Localization: {csv_path.stem}",
        fontsize=14
    )

    fig.tight_layout()

    fig.savefig(
        output_path,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)





def main():

    data_directory = Path(__file__).parent / "data"
    results_directory = Path(__file__).parent / "results"
    results_directory.mkdir(
    parents=True,
    exist_ok=True)

    predictions = predicted_marker_positions()

    orientations = approximate_orientations()

    for filename, expected in predictions.items():

        print("=" * 65)
        print(filename)
        print("=" * 65)

        result = localize_markers(
            data_directory / filename
        )

        resolved = resolve_ambiguity(
            result,
            orientations[filename]
        )

        measured = resolved["markers"]
        plot_projection_signals(
    data_directory / filename,
    result["peaks"],
    expected,
    results_directory / f"{Path(filename).stem}.png")

        errors = np.linalg.norm(
            measured - expected,
            axis=1
        )

        print("\nDetected projection peaks:")

        for axis, peaks in result["peaks"].items():
            print(f"{axis}: {np.round(peaks, 3)} mm")

        print("\nMarker localization results:")

        for i in range(len(expected)):

            print(f"\nM{i + 1}:")

            print(
                f"  Predicted: "
                f"{np.round(expected[i], 3)} mm"
            )

            print(
                f"  Localized: "
                f"{np.round(measured[i], 3)} mm"
            )

            print(
                f"  Localization error: "
                f"{errors[i]:.3f} mm"
            )

        ambiguous_count = sum(
            np.isclose(
                error,
                result["geometry_error_mm"],
                atol=1e-9,
                rtol=0
            )
            for error, _ in result["candidates"]
        )

        print("\nAssociation results:")

        print(
            f"  Total candidates: "
            f"{result['candidate_count']}"
        )

        print(
            f"  Equally optimal geometry candidates: "
            f"{ambiguous_count}"
        )

        print(
            f"  Plausible candidates: "
            f"{resolved['plausible_candidate_count']}"
        )

        print(
            f"  Geometry RMS error: "
            f"{resolved['geometry_error_mm']:.3f} mm"
        )

        print(
            f"  Orientation RMS error: "
            f"{resolved['orientation_error_deg']:.3f} deg"
        )

        print("\nLocalization accuracy:")

        print(
            f"  Mean MLE: "
            f"{np.mean(errors):.3f} mm"
        )

        print(
            f"  RMS MLE: "
            f"{np.sqrt(np.mean(errors ** 2)):.3f} mm"
        )

        print(
            f"  Maximum MLE: "
            f"{np.max(errors):.3f} mm"
        )

        print()


if __name__ == "__main__":
    main()
