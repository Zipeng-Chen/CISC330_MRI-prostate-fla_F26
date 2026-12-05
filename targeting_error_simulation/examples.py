
import csv
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

from targeting_error_simulation.targeting_error_simulation import (
    MARKERS,
    PROSTATE_CENTER,
    PROSTATE_RADIUS,
    MAX_TRE_MM,
    DEFAULT_TRIALS,
    DEFAULT_SEED,
    DEFAULT_MAX_SIGMA_MM,
    DEFAULT_SIGMA_STEP_MM,
    DEFAULT_REFINEMENT_STEP_MM,
    error_amplification,
    find_best_worst_targets,
    sigma_sweep,
    refine_maximum_sigma
)


RESULTS_DIR = Path(__file__).resolve().parent / "results"


# 1. Workspace target locations

def print_target_locations(locations):
    """Report the calculated best and worst target locations."""

    print("\n1. WORKSPACE TARGET LOCATIONS")

    print("Prostate center:", PROSTATE_CENTER, "mm")
    print("Prostate radius:", PROSTATE_RADIUS, "mm")
    print("Marker centroid:", np.round(MARKERS.mean(axis=0), 3))

    print("Grid spacing:", locations["grid_spacing_mm"], "mm")
    print("Targets evaluated:", locations["total_targets"])

    print("\nBest target:")
    print("  Position:", np.round(locations["best_target"], 3), "mm")
    print(
        f"  RMS TRE amplification: "
        f"{locations['best_amplification']:.6f}"
    )

    print("\nWorst target:")
    print("  Position:", np.round(locations["worst_target"], 3), "mm")
    print(
        f"  RMS TRE amplification: "
        f"{locations['worst_amplification']:.6f}"
    )

    ratio = (
        locations["worst_amplification"]
        / locations["best_amplification"]
    )

    print(f"\nWorst-to-best amplification ratio: {ratio:.4f}")
    print(f"Relative increase: {(ratio - 1) * 100:.2f}%")


# 2. Gaussian error sweep results

def print_sweep_results(results):
    """Display TRE statistics for every simulated noise level."""

    print("\n2. GAUSSIAN ERROR SWEEP")

    print(f"Trials per noise level: {DEFAULT_TRIALS}")
    print(f"Random seed: {DEFAULT_SEED}")
    print(f"Maximum allowable TRE: {MAX_TRE_MM:.3f} mm")
    print("Acceptance criterion: 95th-percentile TRE <= maxTRE")

    print()

    print(
        f"{'Sigma':>7}"
        f"{'RMS MLE':>10}"
        f"{'Best RMS':>11}"
        f"{'Worst RMS':>11}"
        f"{'Best P95':>11}"
        f"{'Worst P95':>11}"
        f"{'Best %':>10}"
        f"{'Worst %':>10}"
    )

    for result in results:

        print(
            f"{result['sigma_mm']:7.2f}"
            f"{result['rms_mle_mm']:10.3f}"
            f"{result['rms_mm'][0]:11.3f}"
            f"{result['rms_mm'][1]:11.3f}"
            f"{result['p95_mm'][0]:11.3f}"
            f"{result['p95_mm'][1]:11.3f}"
            f"{result['success_percent'][0]:10.2f}"
            f"{result['success_percent'][1]:10.2f}"
        )

    print("\nAll distances are in millimetres.")


# 3. Maximum tolerable marker localization uncertainty

def print_tolerance(name, tolerance):
    """Report the refined uncertainty threshold for one target."""

    print(f"\n{name}:")

    print(
        f"  Maximum tolerable sigma: "
        f"{tolerance['maximum_sigma_mm']:.3f} mm"
    )

    print(
        f"  Corresponding RMS MLE: "
        f"{tolerance['maximum_rms_mle_mm']:.3f} mm"
    )

    print(
        f"  95th-percentile TRE: "
        f"{tolerance['p95_tre_mm']:.3f} mm"
    )

    print(
        f"  Success percentage: "
        f"{tolerance['success_percent']:.2f}%"
    )

    print(
        f"  First failing sigma: "
        f"{tolerance['first_failing_sigma_mm']:.3f} mm"
    )

    print(
        f"  First failing 95th-percentile TRE: "
        f"{tolerance['first_failing_p95_mm']:.3f} mm"
    )


def print_tolerance_summary(best_tolerance, worst_tolerance):
    """Report the individual and combined uncertainty limits."""

    print("\n3. MAXIMUM TOLERABLE MARKER LOCALIZATION ERROR")

    print_tolerance("Best target", best_tolerance)
    print_tolerance("Worst target", worst_tolerance)

    overall_sigma = min(
        best_tolerance["maximum_sigma_mm"],
        worst_tolerance["maximum_sigma_mm"]
    )

    overall_rms_mle = np.sqrt(3.0) * overall_sigma

    print("\nCombined tolerance for the two evaluated targets:")

    print(
        f"  Maximum tolerable sigma: "
        f"{overall_sigma:.3f} mm"
    )

    print(
        f"  Corresponding RMS MLE: "
        f"{overall_rms_mle:.3f} mm"
    )

    print(
        f"  Sigma refinement interval: "
        f"{DEFAULT_REFINEMENT_STEP_MM:.3f} mm"
    )

    print(
        "\nThe reported tolerance is based on the "
        "95th-percentile TRE criterion."
    )

    return overall_sigma


# 4. Export numerical results

def save_sweep_csv(results):
    """Save the Gaussian error sweep results to CSV."""

    output_path = RESULTS_DIR / "sigma_sweep.csv"

    columns = [
        "sigma_mm",
        "rms_mle_mm",
        "best_mean_tre_mm",
        "worst_mean_tre_mm",
        "best_rms_tre_mm",
        "worst_rms_tre_mm",
        "best_std_tre_mm",
        "worst_std_tre_mm",
        "best_p95_tre_mm",
        "worst_p95_tre_mm",
        "best_max_tre_mm",
        "worst_max_tre_mm",
        "best_success_percent",
        "worst_success_percent"
    ]

    with output_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow(columns)

        for result in results:

            writer.writerow([
                result["sigma_mm"],
                result["rms_mle_mm"],
                result["mean_mm"][0],
                result["mean_mm"][1],
                result["rms_mm"][0],
                result["rms_mm"][1],
                result["std_mm"][0],
                result["std_mm"][1],
                result["p95_mm"][0],
                result["p95_mm"][1],
                result["max_mm"][0],
                result["max_mm"][1],
                result["success_percent"][0],
                result["success_percent"][1]
            ])

    print("\nSaved:", output_path)


def save_tolerance_csv(best_tolerance, worst_tolerance):
    """Save the refined uncertainty thresholds to CSV."""

    output_path = RESULTS_DIR / "mle_tolerance.csv"

    columns = [
        "target",
        "maximum_sigma_mm",
        "maximum_rms_mle_mm",
        "p95_tre_mm",
        "success_percent",
        "first_failing_sigma_mm",
        "first_failing_p95_mm"
    ]

    with output_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow(columns)

        for name, tolerance in [
            ("Best", best_tolerance),
            ("Worst", worst_tolerance)
        ]:

            writer.writerow([
                name,
                tolerance["maximum_sigma_mm"],
                tolerance["maximum_rms_mle_mm"],
                tolerance["p95_tre_mm"],
                tolerance["success_percent"],
                tolerance["first_failing_sigma_mm"],
                tolerance["first_failing_p95_mm"]
            ])

    print("Saved:", output_path)


# 5. TRE versus marker localization uncertainty

def plot_tre_vs_sigma(
    results,
    best_tolerance,
    worst_tolerance
):
    """Plot RMS and 95th-percentile TRE against sigma."""

    sigma = np.array([
        result["sigma_mm"]
        for result in results
    ])

    rms = np.array([
        result["rms_mm"]
        for result in results
    ])

    p95 = np.array([
        result["p95_mm"]
        for result in results
    ])

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.plot(
        sigma,
        p95[:, 0],
        color="tab:blue",
        linewidth=2,
        label="Best target - 95th percentile"
    )

    ax.plot(
        sigma,
        p95[:, 1],
        color="tab:orange",
        linewidth=2,
        label="Worst target - 95th percentile"
    )

    ax.plot(
        sigma,
        rms[:, 0],
        color="tab:blue",
        linestyle="--",
        label="Best target - RMS"
    )

    ax.plot(
        sigma,
        rms[:, 1],
        color="tab:orange",
        linestyle="--",
        label="Worst target - RMS"
    )

    ax.axhline(
        MAX_TRE_MM,
        color="red",
        linestyle=":",
        linewidth=2,
        label=f"Maximum allowable TRE ({MAX_TRE_MM:g} mm)"
    )

    for tolerance, color in [
        (best_tolerance, "tab:blue"),
        (worst_tolerance, "tab:orange")
    ]:

        ax.scatter(
            tolerance["maximum_sigma_mm"],
            tolerance["p95_tre_mm"],
            color=color,
            edgecolor="black",
            s=65,
            zorder=5
        )

    ax.set_title(
        "Target Registration Error vs. Marker Localization Uncertainty"
    )

    ax.set_xlabel("Marker localization standard deviation (mm)")
    ax.set_ylabel("Target registration error (mm)")

    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)

    ax.grid(alpha=0.3)
    ax.legend()

    fig.tight_layout()

    output_path = RESULTS_DIR / "tre_vs_sigma.png"

    fig.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Saved:", output_path)


# 6. Maximum MLE threshold visualization

def plot_tolerance_region(
    results,
    best_tolerance,
    worst_tolerance
):
    """Show the TRE threshold crossings at an enlarged scale."""

    sigma = np.array([
        result["sigma_mm"]
        for result in results
    ])

    p95 = np.array([
        result["p95_mm"]
        for result in results
    ])

    fig, ax = plt.subplots(figsize=(9, 6))

    ax.plot(
        sigma,
        p95[:, 0],
        color="tab:blue",
        marker="o",
        markersize=4,
        label="Best target"
    )

    ax.plot(
        sigma,
        p95[:, 1],
        color="tab:orange",
        marker="o",
        markersize=4,
        label="Worst target"
    )

    ax.axhline(
        MAX_TRE_MM,
        color="red",
        linestyle="--",
        label=f"Maximum allowable TRE ({MAX_TRE_MM:g} mm)"
    )

    for name, tolerance, color in [
        ("Best", best_tolerance, "tab:blue"),
        ("Worst", worst_tolerance, "tab:orange")
    ]:

        maximum_sigma = tolerance["maximum_sigma_mm"]
        p95_tre = tolerance["p95_tre_mm"]

        ax.axvline(
            maximum_sigma,
            color=color,
            linestyle=":",
            alpha=0.8
        )

        ax.scatter(
            maximum_sigma,
            p95_tre,
            color=color,
            edgecolor="black",
            s=80,
            zorder=5
        )

        ax.annotate(
            f"{name}: {maximum_sigma:.2f} mm",
            xy=(maximum_sigma, p95_tre),
            xytext=(10, -30 if name == "Best" else 15),
            textcoords="offset points",
            color=color,
            arrowprops={
                "arrowstyle": "->",
                "color": color
            }
        )

    upper_sigma = max(
        best_tolerance["first_failing_sigma_mm"],
        worst_tolerance["first_failing_sigma_mm"]
    )

    x_limit = min(
        sigma[-1],
        max(1.0, upper_sigma * 1.3)
    )

    ax.set_xlim(0, x_limit)

    visible = sigma <= x_limit

    y_limit = max(
        MAX_TRE_MM * 1.3,
        np.max(p95[visible]) * 1.1
    )

    ax.set_ylim(0, y_limit)

    ax.set_title("Maximum Tolerable Marker Localization Uncertainty")
    ax.set_xlabel("Marker localization standard deviation (mm)")
    ax.set_ylabel("95th-percentile TRE (mm)")

    ax.grid(alpha=0.3)
    ax.legend(loc="upper left")

    fig.tight_layout()

    output_path = RESULTS_DIR / "mle_tolerance.png"

    fig.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Saved:", output_path)


# 7. Spatial TRE sensitivity visualization

def plot_workspace_sensitivity(locations):
    """Visualize analytical TRE amplification in the Y-Z plane."""

    y_values = np.linspace(
        PROSTATE_CENTER[1] - PROSTATE_RADIUS,
        PROSTATE_CENTER[1] + PROSTATE_RADIUS,
        301
    )

    z_values = np.linspace(
        PROSTATE_CENTER[2] - PROSTATE_RADIUS,
        PROSTATE_CENTER[2] + PROSTATE_RADIUS,
        301
    )

    z_grid, y_grid = np.meshgrid(
        z_values,
        y_values
    )

    targets = np.stack(
        (
            np.full_like(y_grid, PROSTATE_CENTER[0]),
            y_grid,
            z_grid
        ),
        axis=-1
    )

    amplification = error_amplification(targets)

    distance = np.linalg.norm(
        targets - PROSTATE_CENTER,
        axis=-1
    )

    amplification = np.ma.masked_where(
        distance > PROSTATE_RADIUS,
        amplification
    )

    fig, ax = plt.subplots(figsize=(9, 7))

    contour = ax.contourf(
        z_grid,
        y_grid,
        amplification,
        levels=25,
        cmap="viridis"
    )

    colorbar = fig.colorbar(
        contour,
        ax=ax
    )

    colorbar.set_label(
        "RMS TRE amplification factor (dimensionless)"
    )

    boundary = plt.Circle(
        (PROSTATE_CENTER[2], PROSTATE_CENTER[1]),
        PROSTATE_RADIUS,
        fill=False,
        color="black",
        linewidth=1.5
    )

    ax.add_patch(boundary)

    best = locations["best_target"]
    worst = locations["worst_target"]

    ax.scatter(
        best[2],
        best[1],
        color="lime",
        edgecolor="black",
        marker="*",
        s=180,
        label="Best target",
        zorder=5
    )

    ax.scatter(
        worst[2],
        worst[1],
        color="red",
        edgecolor="black",
        marker="*",
        s=180,
        label="Worst target",
        zorder=5
    )

    ax.scatter(
        PROSTATE_CENTER[2],
        PROSTATE_CENTER[1],
        color="white",
        edgecolor="black",
        marker="o",
        s=60,
        label="Prostate center",
        zorder=5
    )

    ax.set_title(
        "Spatial Distribution of RMS TRE Amplification (X = 0 mm)"
    )

    ax.set_xlabel("Z position (mm)")
    ax.set_ylabel("Y position (mm)")

    ax.set_aspect("equal")
    ax.legend(loc="upper right")

    fig.tight_layout()

    output_path = RESULTS_DIR / "workspace_sensitivity.png"

    fig.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Saved:", output_path)


# 8. Main experiment

def main():
    """Execute the complete Q7 targeting error experiment."""

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("Q7 - TARGETING ERROR SIMULATION")

    locations = find_best_worst_targets()

    best_target = locations["best_target"]
    worst_target = locations["worst_target"]

    print_target_locations(locations)

    print("\nRunning Monte Carlo Gaussian error sweep...", flush=True)

    results = sigma_sweep(
        best_target,
        worst_target,
        max_sigma_mm=DEFAULT_MAX_SIGMA_MM,
        step_mm=DEFAULT_SIGMA_STEP_MM,
        trials=DEFAULT_TRIALS,
        seed=DEFAULT_SEED
    )

    print_sweep_results(results)

    print("\nRefining uncertainty thresholds...", flush=True)

    best_tolerance = refine_maximum_sigma(
        best_target,
        worst_target,
        results,
        target_index=0,
        step_mm=DEFAULT_REFINEMENT_STEP_MM,
        trials=DEFAULT_TRIALS,
        seed=DEFAULT_SEED
    )

    worst_tolerance = refine_maximum_sigma(
        best_target,
        worst_target,
        results,
        target_index=1,
        step_mm=DEFAULT_REFINEMENT_STEP_MM,
        trials=DEFAULT_TRIALS,
        seed=DEFAULT_SEED
    )

    print_tolerance_summary(
        best_tolerance,
        worst_tolerance
    )

    print("\n4. GENERATED RESULTS")

    save_sweep_csv(results)

    save_tolerance_csv(
        best_tolerance,
        worst_tolerance
    )

    plot_tre_vs_sigma(
        results,
        best_tolerance,
        worst_tolerance
    )

    plot_tolerance_region(
        results,
        best_tolerance,
        worst_tolerance
    )

    plot_workspace_sensitivity(locations)

    print("\nQ7 targeting error simulation completed.")


if __name__ == "__main__":
    main()
