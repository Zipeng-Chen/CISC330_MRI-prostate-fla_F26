
from workspace.workspace import (
    PROSTATE_CENTER,
    PROSTATE_RADIUS,
    joint_limits,
    sample_prostate,
    validate_workspace
)


def main():
    print("Q2 - Robot Workspace Validation")
    print("=" * 45)

    print("\nProstate geometry")
    print(f"Center: {PROSTATE_CENTER} mm")
    print(f"Radius: {PROSTATE_RADIUS:.1f} mm")

    limits = joint_limits()

    names = [
        "Longitudinal translation",
        "Axial rotation",
        "Needle insertion"
    ]

    units = ["mm", "deg", "mm"]

    print("\nRequired joint ranges")

    for name, unit, bounds in zip(names, units, limits):
        lower, upper = bounds

        print(
            f"{name}: "
            f"[{lower:.3f}, {upper:.3f}] {unit}"
        )
        print(f"  Total range: {upper - lower:.3f} {unit}")

    print("\nNumerical workspace validation")

    targets = sample_prostate(n=10000, seed=42)
    results = validate_workspace(targets)

    print(f"Total targets: {results['total_targets']}")
    print(f"Reachable targets: {results['reachable_targets']}")
    print(f"Coverage: {results['coverage_percent']:.2f}%")
    print(f"Maximum reconstruction error: "
          f"{results['max_error_mm']:.6e} mm")
    print(f"Mean reconstruction error: "
          f"{results['mean_error_mm']:.6e} mm")

    passed = (
        results["coverage_percent"] == 100.0
        and results["max_error_mm"] < 1e-9
    )

    print(f"\nValidation: {'PASS' if passed else 'FAIL'}")


if __name__ == "__main__":
    main()
