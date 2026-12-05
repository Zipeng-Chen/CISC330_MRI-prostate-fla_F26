
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

from targeting_workflow.targeting_workflow import (
    TARGETS,
    MARKERS,
    PROSTATE_CENTER,
    PROSTATE_RADIUS,
    SHAFT_RADIUS,
    NUMERICAL_TOLERANCE,
    calculate_all_configurations,
    validate_workflow,
    marker_distances,
)

from mri_to_robot_transform.registration import transform_points


# 1. Output directory and visualization settings

RESULTS_DIR = Path(__file__).resolve().parent / "results"

MARKER_NAMES = ("M1", "M2", "M3")

TARGET_COLORS = {
    "T1": "tab:blue",
    "T2": "tab:orange",
    "T3": "tab:purple",
}

SHAFT_Z_MIN = -110.0
SHAFT_Z_MAX = 30.0

FIGURE_DPI = 200


# 2. Print experimental geometry

def print_experimental_geometry():

    print("\nQ8 - TARGETING WORKFLOW")
    print("\n1. EXPERIMENTAL GEOMETRY")

    print("\nPhantom: Sun Nuclear Model 053L")
    print("Geometry: Idealized spherical prostate")
    print("MRI and robot home frames: Coincident")

    print("\nProstate centre:", PROSTATE_CENTER)
    print("Prostate radius:", PROSTATE_RADIUS, "mm")
    print("Shaft radius:", SHAFT_RADIUS, "mm")

    print("\nReference marker positions (mm):")

    for name, marker in zip(MARKER_NAMES, MARKERS):
        print(f"{name}: {marker}")

    print("\nPrescribed lesion targets (mm):")

    for name, target in TARGETS.items():
        print(f"{name}: {target}")


# 3. Print joint configurations

def print_joint_configurations(configurations):

    print("\n2. TARGET-SPECIFIC JOINT CONFIGURATIONS")

    print(
        f"\n{'Configuration':<15}"
        f"{'Translation (mm)':>20}"
        f"{'Rotation (deg)':>20}"
        f"{'Insertion (mm)':>20}"
    )

    for name, config in configurations.items():

        print(
            f"{name:<15}"
            f"{config['translation_mm']:>20.6f}"
            f"{config['rotation_deg']:>20.6f}"
            f"{config['insertion_mm']:>20.6f}"
        )


# 4. Print predicted marker positions

def print_marker_positions(configurations):

    print("\n3. PREDICTED MRI MARKER POSITIONS")

    for name, config in configurations.items():

        print(f"\nConfiguration: {name}")

        print(
            f"{'Marker':<10}"
            f"{'X (mm)':>15}"
            f"{'Y (mm)':>15}"
            f"{'Z (mm)':>15}"
        )

        for marker_name, marker in zip(
            MARKER_NAMES,
            config["markers_mri"],
        ):

            print(
                f"{marker_name:<10}"
                f"{marker[0]:>15.6f}"
                f"{marker[1]:>15.6f}"
                f"{marker[2]:>15.6f}"
            )

        distances = marker_distances(
            config["markers_mri"]
        )

        print("\nPairwise marker distances:")

        print(f"M1-M2: {distances[0]:.6f} mm")
        print(f"M1-M3: {distances[1]:.6f} mm")
        print(f"M2-M3: {distances[2]:.6f} mm")

        print(
            "Marker geometry error: "
            f"{config['marker_geometry_error_mm']:.6e} mm"
        )


# 5. Print targeting and registration results

def print_targeting_results(configurations):

    print("\n4. TARGETING AND REGISTRATION RESULTS")

    for name, config in configurations.items():

        print(f"\nConfiguration: {name}")

        print("\nShaft pose (current robot to home):")

        print(
            np.array2string(
                config["shaft_pose"],
                precision=6,
                suppress_small=True,
            )
        )

        print("\nRecovered MRI-to-current-robot transform:")

        print(
            np.array2string(
                config["mri_to_robot_transform"],
                precision=6,
                suppress_small=True,
            )
        )

        print(
            "\nRegistration matrix error: "
            f"{config['registration_error']:.6e}"
        )

        print("Needle tip (mm):", config["needle_tip"])

        if config["target"] is not None:

            print("Desired target (mm):", config["target"])

            print(
                "Targeting error: "
                f"{config['targeting_error_mm']:.6e} mm"
            )

            print(
                "Target in current robot frame (mm):",
                config["target_current_robot"],
            )

            print(
                "Expected local needle tip (mm):",
                config["expected_local_tip"],
            )

            print(
                "Local alignment error: "
                f"{config['local_alignment_error_mm']:.6e} mm"
            )

            print(
                "Inside prostate workspace:",
                config["inside_workspace"],
            )

            print(
                "Within joint limits:",
                config["within_joint_limits"],
            )


# 6. Plot idealized prostate phantom

def plot_prostate(ax):

    u = np.linspace(0.0, 2.0 * np.pi, 60)
    v = np.linspace(0.0, np.pi, 40)

    x = (
        PROSTATE_CENTER[0]
        + PROSTATE_RADIUS * np.outer(
            np.cos(u),
            np.sin(v),
        )
    )

    y = (
        PROSTATE_CENTER[1]
        + PROSTATE_RADIUS * np.outer(
            np.sin(u),
            np.sin(v),
        )
    )

    z = (
        PROSTATE_CENTER[2]
        + PROSTATE_RADIUS * np.outer(
            np.ones_like(u),
            np.cos(v),
        )
    )

    ax.plot_surface(
        x,
        y,
        z,
        color="lightskyblue",
        alpha=0.15,
        linewidth=0,
        shade=False,
    )

    ax.plot_wireframe(
        x,
        y,
        z,
        rstride=8,
        cstride=8,
        color="steelblue",
        alpha=0.20,
        linewidth=0.5,
    )

    ax.scatter(
        *PROSTATE_CENTER,
        color="steelblue",
        marker="+",
        s=45,
        label="Prostate centre",
    )


# 7. Plot the cylindrical robot shaft

def plot_shaft(ax, configuration):

    angles = np.linspace(
        0.0,
        2.0 * np.pi,
        50,
    )

    z_values = np.linspace(
        SHAFT_Z_MIN,
        SHAFT_Z_MAX,
        40,
    )

    angle_grid, z_grid = np.meshgrid(
        angles,
        z_values,
    )

    x_grid = SHAFT_RADIUS * np.cos(angle_grid)
    y_grid = SHAFT_RADIUS * np.sin(angle_grid)

    local_points = np.column_stack([
        x_grid.ravel(),
        y_grid.ravel(),
        z_grid.ravel(),
    ])

    transformed = transform_points(
        configuration["shaft_pose"],
        local_points,
    )

    shape = x_grid.shape

    ax.plot_surface(
        transformed[:, 0].reshape(shape),
        transformed[:, 1].reshape(shape),
        transformed[:, 2].reshape(shape),
        color="gray",
        alpha=0.30,
        linewidth=0,
        shade=False,
    )

    local_axis = np.array([
        [0.0, 0.0, SHAFT_Z_MIN],
        [0.0, 0.0, SHAFT_Z_MAX],
    ])

    shaft_axis = transform_points(
        configuration["shaft_pose"],
        local_axis,
    )

    ax.plot(
        shaft_axis[:, 0],
        shaft_axis[:, 1],
        shaft_axis[:, 2],
        color="black",
        linestyle="--",
        linewidth=1.2,
        label="Shaft axis",
    )

    guide_origin = transform_points(
        configuration["shaft_pose"],
        np.zeros(3),
    )

    ax.scatter(
        *guide_origin,
        color="black",
        marker="x",
        s=50,
        label="Guide origin",
    )


# 8. Plot registration markers

def plot_markers(ax, configuration):

    markers = configuration["markers_mri"]

    ax.scatter(
        markers[:, 0],
        markers[:, 1],
        markers[:, 2],
        color="gold",
        edgecolors="black",
        s=65,
        depthshade=False,
        label="MRI markers",
    )

    for name, marker in zip(
        MARKER_NAMES,
        markers,
    ):

        ax.text(
            marker[0] + 2.0,
            marker[1],
            marker[2] + 3.0,
            name,
            fontsize=9,
            color="black",
        )

    # Display the rigid marker triangle.

    triangle = np.vstack([
        markers,
        markers[0],
    ])

    ax.plot(
        triangle[:, 0],
        triangle[:, 1],
        triangle[:, 2],
        color="darkgoldenrod",
        linestyle=":",
        linewidth=1.0,
        alpha=0.7,
    )


# 9. Plot lesion targets

def plot_targets(ax, configuration):

    active_target = configuration["name"]

    for name, target in TARGETS.items():

        active = name == active_target

        ax.scatter(
            *target,
            color=TARGET_COLORS[name],
            marker="o",
            s=100 if active else 40,
            edgecolors="black",
            linewidths=1.0,
            alpha=1.0 if active else 0.65,
            depthshade=False,
            label=(
                f"{name} (active)"
                if active
                else name
            ),
        )

        ax.text(
            target[0] + 2.0,
            target[1],
            target[2] + 3.0,
            name,
            color=TARGET_COLORS[name],
            fontsize=10,
            fontweight="bold",
        )


# 10. Plot the ideal needle trajectory

def plot_needle(ax, configuration):

    if configuration["insertion_mm"] == 0.0:
        return

    trajectory = configuration["needle_trajectory"]

    guide_origin = trajectory[0]

    tip = configuration["needle_tip"]

    # The insertion distance is measured from the
    # guide origin, which lies on the shaft axis.
    #
    # At a 45-degree needle angle, the needle reaches
    # the cylindrical shaft surface after travelling
    # SHAFT_RADIUS * sqrt(2) millimetres.

    exit_depth = SHAFT_RADIUS * np.sqrt(2.0)

    insertion = configuration["insertion_mm"]

    exit_fraction = min(
        exit_depth / insertion,
        1.0,
    )

    shaft_exit = (
        guide_origin
        + exit_fraction * (tip - guide_origin)
    )

    # Internal needle path.

    internal = np.vstack([
        guide_origin,
        shaft_exit,
    ])

    ax.plot(
        internal[:, 0],
        internal[:, 1],
        internal[:, 2],
        color="red",
        linestyle="--",
        linewidth=1.8,
        label="Internal needle path",
    )

    # Needle segment extending beyond the shaft.

    external = np.vstack([
        shaft_exit,
        tip,
    ])

    ax.plot(
        external[:, 0],
        external[:, 1],
        external[:, 2],
        color="red",
        linewidth=2.5,
        label="Inserted needle",
    )

    ax.scatter(
        *tip,
        marker="x",
        color="red",
        s=120,
        linewidths=2.0,
        depthshade=False,
        label="Needle tip",
    )


# 11. Configure consistent 3D axes

def configure_axes(ax):

    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Y (mm)")
    ax.set_zlabel("Z (mm)")

    ax.set_xlim(-45.0, 45.0)
    ax.set_ylim(-95.0, 25.0)
    ax.set_zlim(-135.0, 90.0)

    ax.set_box_aspect([
        90.0,
        120.0,
        225.0,
    ])

    ax.view_init(
        elev=22,
        azim=-55,
    )

    ax.grid(True)


# 12. Draw a complete robot configuration

def draw_configuration(ax, configuration):

    plot_prostate(ax)
    plot_shaft(ax, configuration)
    plot_markers(ax, configuration)
    plot_targets(ax, configuration)
    plot_needle(ax, configuration)

    configure_axes(ax)

    name = configuration["name"]

    translation = configuration["translation_mm"]
    rotation = configuration["rotation_deg"]
    insertion = configuration["insertion_mm"]

    ax.set_title(
        f"{name} configuration\n"
        f"t = {translation:.3f} mm, "
        f"theta = {rotation:.3f} deg\n"
        f"d = {insertion:.3f} mm",
        fontsize=11,
        fontweight="bold",
    )


# 13. Save individual configuration figures

def save_configuration_figure(configuration):

    fig = plt.figure(figsize=(10, 10))

    ax = fig.add_subplot(
        111,
        projection="3d",
    )

    draw_configuration(
        ax,
        configuration,
    )

    ax.legend(
        loc="upper left",
        fontsize=8,
    )

    fig.suptitle(
        "Q8 - MRI-Guided Prostate Phantom Targeting",
        fontsize=14,
        fontweight="bold",
    )

    fig.tight_layout()

    filename = (
        configuration["name"].lower()
        + "_configuration.png"
    )

    output_path = RESULTS_DIR / filename

    fig.savefig(
        output_path,
        dpi=FIGURE_DPI,
        bbox_inches="tight",
    )

    plt.close(fig)

    print(f"Saved: {filename}")


# 14. Save combined configuration figure

def save_combined_figure(configurations):

    fig = plt.figure(figsize=(16, 18))

    for index, configuration in enumerate(
        configurations.values(),
        start=1,
    ):

        ax = fig.add_subplot(
            2,
            2,
            index,
            projection="3d",
        )

        draw_configuration(
            ax,
            configuration,
        )

        ax.legend(
            loc="upper left",
            fontsize=7,
        )

    fig.suptitle(
        "Q8 - Home and Target-Specific Needle Configurations",
        fontsize=16,
        fontweight="bold",
    )

    fig.subplots_adjust(
    left=0.03,
    right=0.97,
    bottom=0.05,
    top=0.91,
    wspace=0.12,
    hspace=0.30,
)

    output_path = (
        RESULTS_DIR
        / "targeting_configurations.png"
    )

    fig.savefig(
        output_path,
        dpi=FIGURE_DPI,
        bbox_inches="tight",
    )

    plt.close(fig)

    print("Saved: targeting_configurations.png")


# 15. Print workflow validation

def print_validation_results(validation):

    print("\n5. WORKFLOW VALIDATION")

    print(
        "\nNumerical tolerance:",
        NUMERICAL_TOLERANCE,
    )

    for name, result in validation["results"].items():

        print(f"\nConfiguration: {name}")

        for check, passed in result["checks"].items():

            status = "PASS" if passed else "FAIL"

            print(f"  {check}: {status}")

        print(
            "  Trajectory endpoint error: "
            f"{result['trajectory_endpoint_error_mm']:.6e} mm"
        )

        status = (
            "PASS"
            if result["passed"]
            else "FAIL"
        )

        print(f"  Overall configuration: {status}")

    print(
        "\nConfigurations validated:",
        validation["passed_configurations"],
        "/",
        validation["total_configurations"],
    )

    overall = (
        "PASS"
        if validation["passed"]
        else "FAIL"
    )

    print("Overall workflow validation:", overall)


# 16. Main validation example

def main():

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    configurations = calculate_all_configurations()

    validation = validate_workflow(
        configurations
    )

    print_experimental_geometry()

    print_joint_configurations(
        configurations
    )

    print_marker_positions(
        configurations
    )

    print_targeting_results(
        configurations
    )

    print_validation_results(
        validation
    )

    print("\n6. GENERATED VISUALIZATIONS")

    for configuration in configurations.values():

        save_configuration_figure(
            configuration
        )

    save_combined_figure(
        configurations
    )

    print("\nQ8 targeting workflow completed.")


if __name__ == "__main__":
    main()
