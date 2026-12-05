# Q4 - Maximum Targeting Error

## 1. Geometry and Assumptions

The cancer lesion and the laser ablation zone are modelled
as ideal spheres.

The given dimensions are:

| Parameter | Diameter | Radius |
| --- | ---: | ---: |
| Laser ablation zone | 12 mm | 6 mm |
| Cancer lesion | 6 mm | 3 mm |

Let:

- $R_a$ be the radius of the ablation zone.
- $R_l$ be the radius of the cancer lesion.
- $C_a$ be the centre of the ablation zone.
- $C_l$ be the centre of the cancer lesion.
- $TRE$ be the Euclidean distance between the two centres.

The analysis assumes a spherical ablation zone of fixed
size, a spherical lesion, and complete geometric coverage
as the criterion for successful targeting.

## 2. Target Registration Error

For this analysis, the target registration error (TRE)
is represented by the Euclidean distance between the
intended lesion centre and the actual ablation centre:

$$
TRE = \|C_a-C_l\|_2
$$

For complete lesion coverage, every point within the
lesion must also lie within the ablation zone.

The farthest point of the lesion from the ablation centre
is located at a distance of:

$$
TRE+R_l
$$

Therefore, complete lesion coverage requires:

$$
TRE+R_l \leq R_a
$$

Rearranging gives:

$$
TRE \leq R_a-R_l
$$

## 3. Maximum Allowable TRE

The radius of the ablation zone is:

$$
R_a=\frac{12}{2}=6 \text{ mm}
$$

The radius of the cancer lesion is:

$$
R_l=\frac{6}{2}=3 \text{ mm}
$$

Substituting these values into the coverage condition:

$$
TRE_{\max}=R_a-R_l
$$

$$
TRE_{\max}=6-3
$$

$$
TRE_{\max}=3 \text{ mm}
$$

Therefore, the maximum allowable target registration
error is **3 mm**.

At exactly 3 mm, the lesion is internally tangent to
the ablation zone and remains completely covered.

If the TRE exceeds 3 mm, a portion of the lesion lies
outside the ablation zone.

## 4. Coverage Conditions

| TRE | Complete Lesion Coverage |
| --- | --- |
| Less than 3 mm | Yes |
| Equal to 3 mm | Yes (internal tangency) |
| Greater than 3 mm | No |

## 5. Software Implementation

The maximum targeting error module calculates the
maximum allowable TRE using the ablation and lesion
diameters.

The implementation provides two reusable functions:

| Function | Description |
| --- | --- |
| `maximum_tre()` | Calculates the maximum allowable TRE for complete lesion coverage. |
| `is_fully_covered()` | Determines whether a given TRE permits complete lesion coverage. |

The implementation supports different ablation and lesion
diameters and validates inputs to reject nonpositive or
nonfinite diameters, negative or nonfinite targeting errors,
and lesions larger than the ablation zone.

No additional Python dependencies are required.

The calculated maximum TRE will be used as the
targeting error threshold in the Q7 simulation.

## 6. Running the Unit Tests

From the repository root, run:

```bash
python -m unittest maximum_targeting_error.test_maximum_targeting_error -v
```

The unit tests verify:

- The analytical maximum TRE of 3 mm.
- Complete coverage when both centres coincide.
- Complete coverage below the maximum TRE.
- Complete coverage at exactly the maximum TRE.
- Incomplete coverage above the maximum TRE.
- Zero allowable TRE for equal sphere diameters.
- Rejection of lesions larger than the ablation zone.
- Rejection of invalid diameters.
- Rejection of invalid targeting errors.

## 7. Running the Validation Example

From the repository root, run:

```bash
python -m maximum_targeting_error.examples
```

Recorded numerical results are available in
[results/validation.txt](results/validation.txt).

## 8. Validation Results

All nine unit tests passed successfully in 0.003 seconds.

The validation example evaluated eight targeting errors
below, at, and above the calculated maximum TRE.

| TRE (mm) | Complete Coverage | Validation |
| ---: | --- | --- |
| 0.0 | Yes | PASS |
| 1.0 | Yes | PASS |
| 2.0 | Yes | PASS |
| 2.9 | Yes | PASS |
| 3.0 | Yes | PASS |
| 3.1 | No | PASS |
| 4.0 | No | PASS |
| 6.0 | No | PASS |

### Validation Summary

| Validation Metric | Result |
| --- | ---: |
| Maximum allowable TRE | 3.000 mm |
| Unit tests passed | 9/9 |
| Coverage validation cases passed | 8/8 |
| Overall validation | PASS |

The software results agree with the analytical derivation.
Complete lesion coverage is maintained for targeting errors
less than or equal to 3 mm.

At exactly 3 mm, the lesion remains completely covered
and is internally tangent to the ablation zone.

Targeting errors greater than 3 mm result in incomplete
lesion coverage.

## 9. Limitations

This analysis considers ideal spherical geometry only.

It does not account for tissue deformation, variations
in thermal ablation size, irregular lesion geometry,
needle deflection, or additional clinical safety margins.

The calculated maximum TRE is therefore a geometric
threshold for complete lesion coverage under the
specified assumptions rather than a clinically validated
safety threshold.

## 10. Conclusion

The maximum allowable targeting error for complete coverage
of a spherical cancer lesion with a diameter of 6 mm using
a spherical laser ablation zone with a diameter of 12 mm
is 3 mm.

This result was derived analytically and verified through
software implementation, nine unit tests, and eight
numerical coverage validation cases.

The maximum TRE of 3 mm will be used as the acceptance
threshold in the Q7 targeting error simulation.