
# Q7: Targeting Error Simulation - Student and Chatbot transcript

[Q7 explanation and results](README.md) | [Q2 transcript](../workspace/transcript.md) | [Q4 transcript](../maximum_targeting_error/transcript.md) | [Q6 transcript](../marker_localization/transcript.md) | [Q8 transcript](../targeting_workflow/transcript.md)

*Condensed reconstruction of the student and chatbot development discussions.*

## 1. Identifying the best and worst targeting locations

**Student:** My initial assumption is that targets farther from the
registration markers would experience larger targeting errors.
However, would simply calculating the distance from the marker
centroid be sufficient to identify the best and worst locations
inside the prostate?

**Chatbot:** Distance from the marker centroid is relevant, but it
does not fully describe how registration uncertainty propagates.

Rotational uncertainty also depends on the spatial distribution
of the markers and the target's position relative to the principal
axes of the marker configuration.

Under the small-error approximation with independent, isotropic
Gaussian marker localization noise:

```text
E[TRE^2] = approximately sigma^2 *
           (3/N + sum(d_k^2/S_k)).
```

Here:

- N is the number of registration markers.
- sigma is the localization standard deviation per coordinate.
- d_k is the perpendicular distance from the target to principal axis k.
- S_k is the sum of squared marker distances from principal axis k.

The RMS targeting error amplification factor is therefore:

```text
A(T) = sqrt(3/N + sum(d_k^2/S_k)).
```

A larger amplification factor indicates greater sensitivity to
marker localization uncertainty.

**Student:** Rather than selecting the best and worst targets
visually, I think we should evaluate this amplification factor
throughout the spherical workspace and refine the locations around
the numerical extrema.

**Chatbot:** That approach combines analytical error propagation
with numerical optimization.

The implementation evaluates 113,081 workspace grid points using
1 mm spacing, followed by local refinement constrained to the
spherical prostate.

The resulting locations were:

| Location | Coordinates (mm) | RMS amplification |
| --- | --- | ---: |
| Best | (0,-39.974,24.034) | 2.387 |
| Worst | (0,-73.889,73.307) | 3.750 |

The worst location has approximately 57.14% greater RMS error
amplification than the best location.

These are numerical estimates of the RMS sensitivity extrema,
rather than formally proven global extrema.

## 2. Simulating Gaussian marker localization uncertainty

**Student:** Since Q6 showed that marker localization errors can
affect registration, I would like to perturb the three MRI marker
coordinates and recalculate the MRI-to-robot transformation for
every trial. Would this be more appropriate than adding Gaussian
noise directly to the target coordinates?

**Chatbot:** Yes. Adding noise directly to the target would bypass
the registration process that the assignment intends to investigate.

For each marker, generate independent Gaussian noise:

```text
epsilon_i ~ N(0, sigma^2 * I)

measured_marker_i = true_marker_i + epsilon_i.
```

For each Monte Carlo trial:

1. Perturb the three MRI marker positions.
2. Recalculate the rigid MRI-to-robot transformation using Q1.
3. Apply the estimated transformation to the target.
4. Calculate the Euclidean targeting error.

```text
TRE = norm(estimated_target - true_target).
```

The same estimated transformation should be applied to both the
best and worst target locations within each trial.

Using 10,000 trials with a per-coordinate standard deviation
of 1 mm produced:

| Metric | Best location | Worst location |
| --- | ---: | ---: |
| Mean TRE (mm) | 2.147 | 3.336 |
| RMS TRE (mm) | 2.399 | 3.778 |
| 95th percentile TRE (mm) | 4.123 | 6.655 |
| Success rate | 80.08% | 48.80% |

The analytical and simulated RMS targeting errors differed by
approximately 0.52% and 0.74% for the best and worst locations,
respectively.

This agreement supports the analytical approximation at the
evaluated noise level.

The simulation isolates registration uncertainty and does not
include needle deflection, mechanical positioning errors,
or tissue deformation.

## 3. Selecting an appropriate statistical acceptance criterion

**Student:** Q4 established a maximum allowable targeting error
of 3 mm. However, I think using the mean TRE as the acceptance
criterion could be misleading because individual trials might
exceed 3 mm even when the mean remains below it.

Would evaluating the 95th percentile be more appropriate?

**Chatbot:** Yes. The mean describes average performance but does
not establish how frequently the targeting requirement is satisfied.

The selected statistical acceptance criterion is:

```text
95th percentile of simulated TRE <= 3 mm.
```

The empirical success rate is also calculated as:

```text
success rate = number of trials with TRE <= 3 mm / N.
```

It would not be appropriate to automatically use a multiplier
such as 1.96*sigma because TRE is a nonnegative Euclidean
magnitude rather than a single Gaussian coordinate.

Registration can also introduce correlations and unequal
variances between targeting error components.

**Student:** To make comparisons between different Gaussian noise
levels more consistent, could we generate the standard Gaussian
samples once and scale them by each tested standard deviation?
I would also like to refine the sweep near the acceptance boundary.

**Chatbot:** Yes. Reusing the same standard Gaussian samples is
a common random numbers technique that reduces random variation
between comparisons at different noise levels.

The implementation performs an initial noise sweep followed
by refinement at 0.01 mm resolution near the acceptance boundary.

The results were:

| Location | Maximum accepted sigma (mm) | 95th percentile TRE (mm) | Success rate |
| --- | ---: | ---: | ---: |
| Best | 0.720 | 2.966 | 95.32% |
| Worst | 0.450 | 2.986 | 95.10% |

The next tested standard deviations, 0.730 mm and 0.460 mm,
respectively, exceeded the 3 mm percentile threshold.

The worst location therefore determines the more conservative
localization tolerance for the two evaluated targets.

These are empirical estimates based on the selected simulation
sample size and sweep resolution, not exact population thresholds.

## 4. Interpreting the maximum allowable marker localization error

**Student:** The worst location satisfies the targeting requirement
at a Gaussian standard deviation of 0.450 mm. However, since
noise is applied independently to three coordinates, I think
reporting 0.450 mm as the RMS three-dimensional marker localization
error would be incorrect. How should these quantities be distinguished?

**Chatbot:** The Gaussian standard deviation describes uncertainty
along each individual coordinate axis.

For independent, zero-mean Gaussian errors with equal variance:

```text
E[MLE^2] = E[epsilon_x^2 + epsilon_y^2 + epsilon_z^2]
         = 3*sigma^2.

RMS MLE = sqrt(3)*sigma.
```

For the worst evaluated location:

```text
sigma_max = 0.450 mm

RMS MLE_max = sqrt(3)*0.450
            = approximately 0.779 mm.
```

Both quantities should be reported explicitly:

| Quantity | Maximum accepted value |
| --- | ---: |
| Per-coordinate Gaussian standard deviation | 0.450 mm |
| Three-dimensional RMS marker localization error | 0.779 mm |

Neither value represents an absolute upper bound on individual
marker errors because Gaussian noise has unbounded support.

**Student:** Since we identified the best and worst locations
using RMS amplification rather than the 95th percentile directly,
I do not think we can claim that the 0.450 mm standard deviation
guarantees 95% success everywhere inside the prostate.

Also, the overlapping projections observed in Q6 could introduce
systematic errors rather than purely independent Gaussian noise.

**Chatbot:** Both limitations are valid.

The locations with the highest RMS targeting error are not
necessarily identical to those with the highest 95th percentile
targeting error.

The calculated tolerance should therefore be described as
satisfying the empirical acceptance criterion at both evaluated
locations, rather than guaranteeing performance throughout the
entire continuous workspace.

Similarly, the Q6 localization errors may contain systematic
bias and correlations caused by overlapping projection signals.
The Gaussian simulation is an idealized uncertainty model rather
than a complete representation of the observed MRI errors.

All 20 Q7 unit tests passed, and the complete repository passed
all 57 tests at this stage of development.
