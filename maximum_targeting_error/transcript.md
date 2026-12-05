
# Q4: Maximum Targeting Error - Student and Chatbot transcript

[Q4 explanation and results](README.md) | [Q2 transcript](../workspace/transcript.md) | [Q6 transcript](../marker_localization/transcript.md) | [Q7 transcript](../targeting_error_simulation/transcript.md) | [Q8 transcript](../targeting_workflow/transcript.md)

*Condensed reconstruction of the student and chatbot development discussions.*

## 1. Deriving the maximum allowable targeting error

**Student:** Given the ablation diameter of 12 mm and lesion diameter
of 6 mm, why would subtracting the diameters not give the maximum
allowable targeting error?

**Chatbot:** Targeting error measures the displacement between the
centres of the two spheres, so the calculation must use their radii.

For complete lesion coverage:

```text
TRE + lesion radius <= ablation radius

TRE_max = 12/2 - 6/2
        = 3 mm.
```

If the centres were displaced by 6 mm, the farthest lesion boundary
would be 9 mm from the ablation centre, exceeding its 6 mm radius.

The maximum allowable targeting error is therefore 3 mm.

## 2. Investigating boundary conditions

**Student:** So if the targeting error is exactly 3 mm, the lesion
should still be completely covered because its farthest point touches
the ablation boundary. Would it therefore be more appropriate to use
an inclusive comparison rather than a strict inequality in Python?

**Chatbot:** Yes. This configuration represents internal tangency.
The lesion remains completely inside or on the ablation boundary.

The appropriate comparison is:

```python
tre_mm <= maximum_tre()
```

Your reasoning also suggests useful boundary tests:

| TRE (mm) | Expected coverage |
| ---: | --- |
| 2.9 | Complete |
| 3.0 | Complete |
| 3.1 | Incomplete |

Exactly 3 mm satisfies the mathematical requirement but leaves no
additional margin for physical uncertainty.

**Student:** Following the same reasoning, equal sphere diameters
should produce a maximum TRE of zero. If the lesion is larger than
the ablation zone, I think the implementation should reject the
geometry instead of returning a negative targeting threshold.

**Chatbot:** Correct. Complete coverage is impossible when the lesion
is larger than the ablation zone, even when their centres coincide.
Raising a `ValueError` appropriately distinguishes impossible geometry
from a valid zero-error threshold.

These boundary conditions are covered by the nine Q4 unit tests,
all of which passed.

## 3. Applying the threshold to the targeting error simulation

**Student:** Since the 3 mm threshold will also be needed in Q7, I
think it would be better to reuse the `maximum_tre()` function rather
than hardcode the value again. However, does a 3 mm maximum TRE also
mean that the allowable marker localization error is 3 mm?

**Chatbot:** Reusing the function is appropriate because it avoids
duplicating the geometric calculation.

However, marker localization error (MLE) and target registration
error (TRE) are different quantities. Registration errors can be
amplified depending on the marker geometry and target location.

Q7 must therefore simulate marker localization uncertainty and
evaluate the resulting targeting errors against the Q4 threshold.

The selected statistical criterion is:

```text
95th percentile of simulated TRE <= 3 mm.
```

This allows the maximum acceptable marker localization uncertainty
to be estimated rather than assuming it equals the targeting
error threshold.

The 3 mm threshold also assumes spherical lesion and ablation
geometry. It does not account for tissue deformation, irregular
lesion boundaries, or additional clinical treatment margins.

The analytical calculation is implemented in
[maximum_targeting_error.py](maximum_targeting_error.py), with
boundary and input validation tests in
[test_maximum_targeting_error.py](test_maximum_targeting_error.py).

All nine unit tests and eight numerical validation cases passed.
Further details are available in the [Q4 README](README.md).
