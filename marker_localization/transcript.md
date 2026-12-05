
# Q6: MRI Marker Localization - Student and Chatbot transcript

[Q6 explanation and results](README.md) | [Q2 transcript](../workspace/transcript.md) | [Q4 transcript](../maximum_targeting_error/transcript.md) | [Q7 transcript](../targeting_error_simulation/transcript.md) | [Q8 transcript](../targeting_workflow/transcript.md)


## 1. Improving marker localization from MRI projection signals

**Student:** Since the MRI datasets have a sampling interval of 1 mm,
I initially considered using the coordinates of the highest intensity
samples as the marker centres. However, this would restrict the
estimated coordinates to integer positions. Could interpolation
provide better localization accuracy?

**Chatbot:** Yes. Quadratic interpolation around a detected peak
can estimate its centre at sub-sample resolution.

Before detecting peaks, a weighted three-point smoothing filter
can reduce local intensity fluctuations:

```text
smooth[i] = (signal[i-1] + 2*signal[i] + signal[i+1])/4.
```

For a detected peak with neighbouring intensities L, C, and R,
the quadratic interpolation offset is:

```text
delta = 0.5*(L-R)/(L-2*C+R).
```

With a sampling interval of 1 mm:

```text
estimated position = sampled peak position + delta*1 mm.
```

For example, an estimated offset of 0.3 gives a marker position
of -59.7 mm when the sampled peak is at -60 mm.

However, sub-sample resolution does not guarantee sub-millimetre
accuracy. Noise, overlapping peaks, and asymmetric signal shapes
can still introduce localization errors.

The implementation combines smoothing, adaptive peak detection,
and quadratic interpolation rather than relying exclusively on
the maximum intensity samples.

## 2. Handling overlapping marker projections

**Student:** I noticed that some MRI projection signals contain fewer
than three distinct peaks even though there are three registration
markers. Instead of forcing the algorithm to detect three peaks,
could we allow multiple markers to share the same projected
coordinate?

**Chatbot:** That is appropriate because the MRI signals represent
one-dimensional projections of three-dimensional marker positions.

For example, the reference marker coordinates are:

| Marker | X (mm) | Y (mm) | Z (mm) |
| --- | ---: | ---: | ---: |
| M1 | 0 | -60 | -100 |
| M2 | 0 | 0 | -100 |
| M3 | 0 | -10 | -20 |

All three markers share the same X-coordinate, while M1 and M2
also share the same Z-coordinate.

The ideal home configuration therefore contains:

```text
X projection: 1 distinct marker position
Y projection: 3 distinct marker positions
Z projection: 2 distinct marker positions.
```

Forcing three distinct peaks on every axis could incorrectly
identify noise as additional markers.

The implementation instead enumerates possible coordinate
assignments while allowing detected peaks to be reused.

Every detected peak must be represented in the candidate
assignment, but multiple markers may share that peak.

The observed peak counts were:

| Dataset | X peaks | Y peaks | Z peaks |
| --- | ---: | ---: | ---: |
| Ideal home | 1 | 3 | 2 |
| Rx30 | 1 | 2 | 3 |
| Rx30 Ry30 | 3 | 2 | 3 |
| Rx30 Rz15 | 2 | 2 | 3 |

This approach accommodates overlapping projections without
artificially introducing additional marker coordinates.

However, assigning a shared peak to multiple markers can introduce
error when their actual projected coordinates are close but
not identical.

## 3. Resolving geometric ambiguity

**Student:** Since the markers are rigidly attached to the robot,
their pairwise distances should remain constant after rotation.
I think we can use these distances to rank possible coordinate
assignments. But could two different assignments preserve the
same marker distances?

**Chatbot:** Yes. Pairwise distances provide a useful geometric
constraint, but they do not necessarily determine a unique
orientation or coordinate assignment.

The reference distances are:

```text
D12 = 60.000 mm
D13 = 94.340 mm
D23 = 80.623 mm.
```

Each candidate marker configuration can be evaluated using:

```text
geometry error = sqrt(
    ((d12-D12)^2 + (d13-D13)^2 + (d23-D23)^2)/3
).
```

The candidate with the lowest error best preserves the reference
marker geometry according to this metric.

However, reflected or differently oriented configurations can
preserve identical pairwise distances.

This ambiguity was observed in the supplied MRI datasets.

**Student:** Rather than using the exact ground-truth rotation to
select the correct candidate, could we use an approximate expected
robot orientation to distinguish geometrically plausible solutions?

**Chatbot:** Yes. An approximate orientation can provide additional
information without requiring the exact ground-truth marker
coordinates.

The implementation first retains candidates whose geometry
errors are within 2 mm of the minimum geometry error.

It then ranks these candidates using the angular discrepancy
between their relative marker displacement vectors and the
expected orientation.

For example, the Rx30 dataset uses an approximate rotation
of 25 degrees rather than the exact 30-degree rotation.

For the Rx30 Rz15 dataset, geometry-only association produced
a lower distance residual but an incorrect X-coordinate assignment.
Orientation-assisted association resolved this ambiguity.

The orientation estimates are derived from the known experimental
scenarios. Therefore, the method should be described as
orientation-assisted localization rather than completely
independent marker identification.

## 4. Evaluating localization accuracy and limitations

**Student:** The algorithm successfully identifies marker coordinates
for all four datasets, but I noticed that some localization errors
are larger than the 3 mm targeting threshold calculated in Q4.
Can we conclude that these configurations would fail the targeting
requirement, or should localization and targeting errors be
evaluated separately?

**Chatbot:** They should be evaluated separately.

Marker localization error (MLE) measures the discrepancy between
an estimated marker centre and its ground-truth position:

```text
MLE_i = norm(estimated_marker_i - true_marker_i).
```

Target registration error (TRE) measures the discrepancy at a
target after registration.

The relationship between these errors depends on the marker
geometry, target location, and registration transformation.

The observed localization results were:

| Dataset | Mean MLE (mm) | RMS MLE (mm) | Maximum MLE (mm) |
| --- | ---: | ---: | ---: |
| Ideal home | 1.694 | 1.697 | 1.759 |
| Rx30 | 2.558 | 2.743 | 3.930 |
| Rx30 Ry30 | 2.501 | 2.632 | 3.605 |
| Rx30 Rz15 | 2.541 | 2.783 | 4.115 |

The rotated configurations exhibit larger localization errors,
particularly for M3, where overlapping projections affect
coordinate estimation.

An individual marker error exceeding 3 mm does not directly
establish that the corresponding target registration error
exceeds 3 mm.

Q7 investigates this relationship through Gaussian error
propagation and Monte Carlo simulation.

However, the localization errors observed in Q6 should not
automatically be treated as independent, zero-mean Gaussian
noise. Projection overlap and systematic localization bias
may violate those assumptions.

All 12 Q6 unit tests passed, including tests for peak detection,
overlapping coordinate assignments, geometric ambiguity,
orientation-assisted association, and dataset localization.

Passing these tests verifies the implemented methodology
against its expected behaviour. It does not establish that
the achieved localization accuracy is sufficient for a
physical treatment procedure.
