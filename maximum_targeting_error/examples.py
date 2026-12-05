
from maximum_targeting_error.maximum_targeting_error import (
    ABLATION_DIAMETER_MM,
    LESION_DIAMETER_MM,
    maximum_tre,
    is_fully_covered
)


def main():
    print("Q4 - Maximum Targeting Error Validation")
    print("=" * 45)

    print("\nGeometry")

    print(f"Ablation diameter: {ABLATION_DIAMETER_MM:.1f} mm")
    print(f"Ablation radius: {ABLATION_DIAMETER_MM / 2:.1f} mm")

    print(f"Lesion diameter: {LESION_DIAMETER_MM:.1f} mm")
    print(f"Lesion radius: {LESION_DIAMETER_MM / 2:.1f} mm")

    threshold = maximum_tre()

    print("\nMaximum allowable targeting error")
    print(f"Maximum TRE: {threshold:.3f} mm")

    print("\nLesion coverage validation")

    test_cases = [
        (0.0, True),
        (1.0, True),
        (2.0, True),
        (2.9, True),
        (3.0, True),
        (3.1, False),
        (4.0, False),
        (6.0, False)
    ]

    passed = True

    for tre, expected in test_cases:
        covered = is_fully_covered(tre)

        status = "PASS" if covered == expected else "FAIL"
        coverage = "Yes" if covered else "No"

        print(
            f"TRE: {tre:.1f} mm | "
            f"Complete coverage: {coverage} | {status}"
        )

        if covered != expected:
            passed = False

    passed = passed and abs(threshold - 3.0) < 1e-9

    print(f"\nValidation: {'PASS' if passed else 'FAIL'}")


if __name__ == "__main__":
    main()
