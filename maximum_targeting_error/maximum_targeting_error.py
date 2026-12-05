
import math


ABLATION_DIAMETER_MM = 12.0
LESION_DIAMETER_MM = 6.0


def maximum_tre(
    ablation_diameter=ABLATION_DIAMETER_MM,
    lesion_diameter=LESION_DIAMETER_MM
):
    """Calculate the maximum TRE for complete lesion coverage."""

    if not all(math.isfinite(value) for value in (
        ablation_diameter, lesion_diameter
    )):
        raise ValueError("Diameters must be finite")

    if ablation_diameter <= 0 or lesion_diameter <= 0:
        raise ValueError("Diameters must be positive")

    if lesion_diameter > ablation_diameter:
        raise ValueError(
            "Ablation zone is too small to cover the lesion"
        )

    ablation_radius = ablation_diameter / 2.0
    lesion_radius = lesion_diameter / 2.0

    return ablation_radius - lesion_radius


def is_fully_covered(
    tre_mm,
    ablation_diameter=ABLATION_DIAMETER_MM,
    lesion_diameter=LESION_DIAMETER_MM
):
    """Determine whether the lesion is completely covered."""

    if not math.isfinite(tre_mm) or tre_mm < 0:
        raise ValueError("TRE must be finite and nonnegative")

    threshold = maximum_tre(
        ablation_diameter, lesion_diameter
    )

    return tre_mm <= threshold
