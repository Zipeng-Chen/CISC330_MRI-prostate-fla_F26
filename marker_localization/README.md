
# Q6 - MRI Marker Localization

## 1. Problem Description

The objective is to design and implement a method to localize
the three robot markers (M1, M2, and M3) in the MRI coordinate
frame using frequency-encoded measurements acquired independently
along the X, Y, and Z axes.

The following measurement conditions are specified:

- Marker diameter: 5 mm
- Markers: Gadolinium-filled caplets
- MRI field of view: 250 x 250 x 250 mm<sup>3</sup>
- Spatial sampling: 1 mm isotropic
- Samples per projection: 250
- Normalized signal intensity: 0 to 1
- Signal precision: two decimal places
- Nonuniform receiving coil sensitivity
- Signal noise and localization uncertainty

The proposed method consists of signal smoothing, adaptive peak
detection, sub-sample peak localization, rigid geometry matching,
and orientation-assisted marker association.

The implementation uses NumPy for numerical processing and
Matplotlib for visualization, consistent with the existing
repository dependencies.

## 2. Known Marker Geometry

The marker coordinates in the robot home frame are obtained
from the registration module implemented in Part A.

| Marker | X (mm) | Y (mm) | Z (mm) |
|--------|-------:|-------:|-------:|
| M1 | 0 | -60 | -100 |
| M2 | 0 | 0 | -100 |
| M3 | 0 | -10 | -20 |

Since the markers are rigidly attached to the robot, their
pairwise distances remain constant under rigid translation
and rotation.

The Euclidean distance between two markers is:

$$
d_{ij}=\|M_i-M_j\|_2
$$

The reference marker distances are:

$$
d_{12}=60.000\ \mathrm{mm}
$$

$$
d_{13}=\sqrt{50^2+80^2}
=94.340\ \mathrm{mm}
$$

$$
d_{23}=\sqrt{10^2+80^2}
=80.623\ \mathrm{mm}
$$

These known distances are used to evaluate candidate
marker configurations.

## 3. Peak Detection

### 3.1 CSV Loading

Each supplied CSV file contains four columns:

- position_mm: spatial position in millimetres
- X: normalized X-axis projection signal
- Y: normalized Y-axis projection signal
- Z: normalized Z-axis projection signal

The software validates the column names, number of samples,
spatial sampling interval, finite values, and normalized
signal intensity range.

### 3.2 Signal Smoothing

The original MRI signals contain background noise that may
introduce unwanted local maxima.

A three-sample weighted moving average is applied independently
to each projection:

$$
\tilde{s}_i=
\frac{s_{i-1}+2s_i+s_{i+1}}{4}
$$

The corresponding smoothing kernel is:

$$
h=\frac{1}{4}[1,2,1]
$$

Edge padding is used to preserve the original signal length.

This reduces short-scale signal fluctuations while preserving
the principal marker peaks.

The original and smoothed signals are displayed in the
validation figures to illustrate the effect of smoothing.

### 3.3 Adaptive Detection Threshold

The background intensity is estimated using the median
of the smoothed signal:

$$
b=\mathrm{median}(\tilde{s})
$$

The median absolute deviation (MAD) is calculated as:

$$
MAD=\mathrm{median}(|\tilde{s}_i-b|)
$$

A robust estimate of the background noise is:

$$
\sigma_n=1.4826\,MAD
$$

The detection threshold is defined as:

$$
T=\max(0.12,b+4\sigma_n)
$$

A sample is considered a candidate peak when:

- Its smoothed intensity is greater than or equal to T.
- Its intensity is greater than the preceding sample.
- Its intensity is greater than or equal to the following sample.

Candidate peaks are examined in descending order of intensity.

A minimum spatial separation of 4 mm is enforced between
selected peaks to reduce duplicate detections within the
same marker response.

The minimum intensity threshold was initially set to 0.15.
However, this excluded the weaker M3 Z-axis projection in
the X30 dataset, whose smoothed peak intensity was 0.14.

Reducing the minimum threshold to 0.12 recovered this peak
without introducing additional detected peaks in the other
supplied datasets.

The threshold and minimum separation are empirical
implementation parameters rather than scanner-specified
constants.

### 3.4 Sub-Sample Peak Localization

The spatial sampling interval is 1 mm. However, the actual
marker centre does not necessarily coincide with a sampled
position.

Quadratic interpolation is applied around each detected
local maximum.

Let L, C, and R represent the smoothed signal intensities
immediately before, at, and after the detected peak.

The estimated sample offset is:

$$
\delta=
\frac{L-R}{2(L-2C+R)}
$$

The offset is restricted to the interval [-0.5, 0.5].

If the denominator is approximately zero, the original
sample position is retained.

The estimated spatial coordinate is:

$$
\hat{p}=p_i+\delta\Delta p
$$

where:

$$
\Delta p=1\ \mathrm{mm}
$$

This provides sub-sample coordinate estimates, although
it does not guarantee sub-millimetre localization accuracy.

## 4. Marker Association

### 4.1 Candidate Generation

The independent X, Y, and Z projections provide spatial
coordinates but do not directly identify which coordinates
belong to each physical marker.

All possible assignments of the detected coordinates to
M1, M2, and M3 are therefore enumerated.

Repeated coordinates are permitted when multiple markers
share an overlapping projection.

Every detected peak must be represented in each candidate
configuration.

For example, in the ideal home configuration:

- All three markers overlap along X.
- M1 and M2 overlap along Z.
- All three markers have distinct Y coordinates.

The number of possible configurations is sufficiently
small to permit exhaustive enumeration.

### 4.2 Rigid Geometry Matching

For each candidate configuration, the reconstructed
pairwise marker distances are compared with the known
reference distances.

The geometry RMS error is defined as:

$$
E_g=
\sqrt{
\frac{1}{3}
\sum_{i<j}
(\hat{d}_{ij}-d_{ij})^2
}
$$

where:

- d represents the reference marker distance.
- The estimated distance is calculated from the
  reconstructed marker coordinates.

Candidates are ranked in ascending order of geometry error.

A smaller geometry error indicates greater consistency
with the known rigid marker configuration.

However, pairwise distances alone cannot always uniquely
identify the correct marker configuration because reflected
configurations can preserve the same distances.

## 5. Overlapping Peaks and Ambiguity Resolution

### 5.1 Overlapping Projections

Multiple markers can produce a single detected peak when
their projected coordinates are identical or sufficiently
close.

The implementation allows multiple markers to share the
same detected projection coordinate.

This permits reconstruction when fewer than three peaks
are detected along an axis.

The observed projection peak counts are:

| Configuration | X Peaks | Y Peaks | Z Peaks |
|---------------|--------:|--------:|--------:|
| Ideal Home | 1 | 3 | 2 |
| X30 | 1 | 2 | 3 |
| X30 Z15 | 2 | 2 | 3 |
| X30 Y30 | 3 | 2 | 3 |

When nearby but distinct marker projections overlap,
assigning the same detected coordinate to both markers
introduces residual localization uncertainty.

The method handles overlapping peaks through shared
coordinate assignments rather than explicitly separating
the individual overlapping signal contributions.

Signal amplitude is not used as a marker identifier
because the receiving coil has nonuniform sensitivity.

This is consistent with the different marker peak
amplitudes observed in the supplied MRI signals.

### 5.2 Geometric Ambiguity

The following ambiguity was observed using rigid
geometry matching alone:

| Configuration | Candidates | Minimum Geometry Error (mm) | Equally Optimal Candidates |
|---------------|-----------:|----------------------------:|---------------------------:|
| Ideal Home | 36 | 0.294 | 2 |
| X30 | 36 | 1.209 | 2 |
| X30 Z15 | 216 | 0.492 | 4 |
| X30 Y30 | 216 | 1.415 | 2 |

All four datasets produced multiple configurations
with equally optimal geometry errors.

In particular, the X30 Z15 dataset produced four
configurations with the same minimum geometry error.

The candidate with the lowest geometry error did not
necessarily provide the correct marker association.

Additional orientation information was therefore
introduced to distinguish geometrically plausible
configurations.

### 5.3 Orientation-Assisted Association

An approximate robot orientation is used as additional
information during marker association.

First, geometrically plausible candidates are retained
using the following condition:

$$
E_g\leq E_{\min}+2\ \mathrm{mm}
$$

where the minimum geometry error is obtained from all
enumerated candidate configurations.

The 2 mm tolerance is an empirical design parameter
that permits consideration of configurations whose
pairwise distances have been affected by localization
uncertainty.

For each retained candidate, the relative marker
displacement vectors are compared with those obtained
from an approximate robot orientation.

The reconstructed displacement vector is:

$$
\hat{v}_{ij}=\hat{M}_j-\hat{M}_i
$$

The approximately expected displacement vector is:

$$
v_{ij}=R_{\mathrm{prior}}(M_j-M_i)
$$

The angular discrepancy between corresponding vectors
is calculated as:

$$
\alpha_{ij}=
\cos^{-1}
\left(
\frac{\hat{v}_{ij}\cdot v_{ij}}
{\|\hat{v}_{ij}\|\|v_{ij}\|}
\right)
$$

The orientation RMS error is:

$$
E_o=
\sqrt{
\frac{
\alpha_{12}^2+
\alpha_{13}^2+
\alpha_{23}^2
}{3}
}
$$

The geometrically plausible candidate with the lowest
orientation error is selected.

Geometry error is used as a secondary ranking criterion.

Using relative displacement vectors makes the orientation
comparison independent of robot translation.

### 5.4 Approximate Orientation Assumptions

The following approximate orientations were used:

| Configuration | Approximate Orientation |
|---------------|-------------------------|
| Ideal Home | Identity |
| X30 | X25 |
| X30 Z15 | X25 followed by Z10 |
| X30 Y30 | X25 followed by Y25 |

The approximate orientations differ from the exact
ground-truth rotations in the three rotated configurations.

These priors are derived from approximate knowledge of
the supplied test scenarios rather than independent
orientation measurements.

In a practical application, approximate orientation
information would need to be obtained from an independent
source, such as a previously established robot pose or
the initial positioning procedure.

The exact predicted marker coordinates are not supplied
to the association algorithm.

Nevertheless, the results demonstrate orientation-assisted
localization rather than fully independent reconstruction
from the three MRI projections alone.

## 6. Predicted Marker Positions

The theoretical marker positions are calculated from the
known home marker coordinates and the specified ground-truth
rotations.

The predicted positions are used to evaluate localization
accuracy.

For a rigid rotation about the common origin:

$$
M_i^{MRI}=RM_i^{rob}
$$

The rotation matrices about the X, Y, and Z axes are:

$$
R_x(\theta)=
\begin{bmatrix}
1&0&0\\
0&\cos\theta&-\sin\theta\\
0&\sin\theta&\cos\theta
\end{bmatrix}
$$

$$
R_y(\theta)=
\begin{bmatrix}
\cos\theta&0&\sin\theta\\
0&1&0\\
-\sin\theta&0&\cos\theta
\end{bmatrix}
$$

$$
R_z(\theta)=
\begin{bmatrix}
\cos\theta&-\sin\theta&0\\
\sin\theta&\cos\theta&0\\
0&0&1
\end{bmatrix}
$$

### 6.1 Case 1 - Ideal Home

The robot and MRI coordinate frames coincide.

$$
R_1=I_3
$$

### 6.2 Case 2 - Home Rotation X30

The entire robot is rotated by 30 degrees about the
positive X-axis.

$$
R_2=R_x(30^\circ)
$$

### 6.3 Case 3 - Home Rotation X30 Z15

The robot is first rotated by 30 degrees about the
positive X-axis and subsequently by 15 degrees about
the positive scanner Z-axis.

$$
R_3=R_z(15^\circ)R_x(30^\circ)
$$

### 6.4 Case 4 - Home Rotation X30 Y30

The robot is first rotated by 30 degrees about the
positive X-axis and subsequently by 30 degrees about
the positive scanner Y-axis.

$$
R_4=R_y(30^\circ)R_x(30^\circ)
$$

The multiplication order accounts for the second rotation
being performed about a scanner coordinate axis.

### 6.5 Dataset Naming

The supplied CSV filenames reverse the numbering of
Cases 3 and 4 relative to the assignment description.

| Assignment Case | Original CSV File |
|-----------------|-------------------|
| Case 1 - Ideal Home | Case-1-ideal_home.csv |
| Case 2 - X30 | Case-2-rx30.csv |
| Case 3 - X30 Z15 | Case-4-rx30_rz15.csv |
| Case 4 - X30 Y30 | Case-3-rx30_ry30.csv |

The original filenames are preserved to maintain
consistency with the supplied datasets.

The generated figures also retain the original CSV
filenames in their titles.

The following experimental results are organized according
to the case numbering in the assignment description.

## 7. Experimental Results

The marker localization error (MLE) is defined as the
Euclidean distance between the localized marker position
and its predicted position:

$$
MLE_i=\|\hat{M}_i-M_i^{MRI}\|_2
$$

The mean marker localization error is:

$$
MLE_{\mathrm{mean}}=
\frac{1}{3}\sum_{i=1}^{3}MLE_i
$$

The RMS marker localization error is:

$$
MLE_{\mathrm{RMS}}=
\sqrt{
\frac{1}{3}\sum_{i=1}^{3}MLE_i^2
}
$$

The maximum marker localization error is:

$$
MLE_{\max}=\max(MLE_1,MLE_2,MLE_3)
$$

All coordinates and localization errors reported below
are expressed in millimetres.

### 7.1 Figure Interpretation

Each validation figure contains three subplots corresponding
to the X, Y, and Z frequency-encoded projections.

The following visual conventions are used consistently:

- Grey solid line: original MRI signal.
- Blue solid line: smoothed MRI signal.
- Red dashed vertical line: detected peak position.
- Green dotted vertical line: predicted marker position.

The horizontal axis represents spatial position in
millimetres.

The vertical axis represents normalized signal intensity.

The proximity of the red and green vertical lines
illustrates projection-level localization accuracy.

Multiple predicted marker positions may coincide or
appear near a single detected peak when projections overlap.

The figures visualize peak detection and overlapping
projections. The numerical marker tables additionally
evaluate the resulting three-dimensional associations.

### 7.2 Case 1 - Ideal Home

| Marker | Predicted (X,Y,Z) | Localized (X,Y,Z) | MLE |
|--------|-------------------|-------------------|----:|
| M1 | (0,-60,-100) | (1.300,-60.000,-98.816) | 1.759 |
| M2 | (0,0,-100) | (1.300,-0.036,-98.816) | 1.759 |
| M3 | (0,-10,-20) | (1.300,-10.214,-19.154) | 1.566 |

Detected projection peaks:

| Axis | Detected Positions (mm) |
|------|-------------------------|
| X | 1.300 |
| Y | -60.000, -10.214, -0.036 |
| Z | -98.816, -19.154 |

![Case 1 - Ideal Home MRI projections](results/Case-1-ideal_home.png)

**Figure 1.** Original and smoothed MRI signals,
detected peaks, and predicted marker positions for
the ideal home configuration.

The X-axis projection contains one dominant peak because
all three markers share the same theoretical X-coordinate.

The Y-axis projection contains three distinguishable
peaks corresponding to the three individual markers.

The Z-axis projection contains two peaks because M1 and
M2 share the same theoretical Z-coordinate.

The detected Y-axis peaks closely match the predicted
positions. Small systematic offsets are visible along
the X and Z axes.

The ideal home configuration produced the lowest
overall localization error.

| Metric | Result |
|--------|-------:|
| Total candidates | 36 |
| Equally optimal geometry candidates | 2 |
| Plausible candidates | 2 |
| Geometry RMS error | 0.294 mm |
| Orientation RMS error | 0.090 degrees |
| Mean MLE | 1.694 mm |
| RMS MLE | 1.697 mm |
| Maximum MLE | 1.759 mm |

### 7.3 Case 2 - Home Rotation X30

| Marker | Predicted (X,Y,Z) | Localized (X,Y,Z) | MLE |
|--------|-------------------|-------------------|----:|
| M1 | (0,-1.962,-116.603) | (1.311,-2.333,-115.000) | 2.103 |
| M2 | (0,50.000,-86.603) | (1.311,49.633,-85.684) | 1.642 |
| M3 | (0,1.340,-22.321) | (1.311,-2.333,-21.833) | 3.930 |

Detected projection peaks:

| Axis | Detected Positions (mm) |
|------|-------------------------|
| X | 1.311 |
| Y | -2.333, 49.633 |
| Z | -115.000, -85.684, -21.833 |

![Case 2 - X30 MRI projections](results/Case-2-rx30.png)

**Figure 2.** Original and smoothed MRI signals,
detected peaks, and predicted marker positions after
a 30-degree rotation about the X-axis.

Rotation about the X-axis preserves the theoretical
X-coordinates of all three markers. Consequently,
the X-axis projection contains one dominant peak.

The Y-axis projection contains two detected peaks.
The predicted Y-coordinates of M1 and M3 are separated
by approximately 3.302 mm, resulting in overlapping
marker responses.

The Z-axis projection contains three distinguishable
peaks.

The relatively weak third Z-axis peak near -22 mm is
successfully detected using the selected adaptive
threshold.

M3 experiences the largest localization error because
its Y-coordinate is assigned to the same detected
projection peak as M1.

| Metric | Result |
|--------|-------:|
| Total candidates | 36 |
| Equally optimal geometry candidates | 2 |
| Plausible candidates | 2 |
| Geometry RMS error | 1.209 mm |
| Orientation RMS error | 6.269 degrees |
| Mean MLE | 2.558 mm |
| RMS MLE | 2.743 mm |
| Maximum MLE | 3.930 mm |

### 7.4 Case 3 - Home Rotation X30 Z15

| Marker | Predicted (X,Y,Z) | Localized (X,Y,Z) | MLE |
|--------|-------------------|-------------------|----:|
| M1 | (0.508,-1.895,-116.603) | (1.720,-2.233,-115.016) | 2.025 |
| M2 | (-12.941,48.296,-86.603) | (-11.795,48.375,-85.667) | 1.481 |
| M3 | (-0.347,1.294,-22.321) | (1.720,-2.233,-21.844) | 4.115 |

Detected projection peaks:

| Axis | Detected Positions (mm) |
|------|-------------------------|
| X | -11.795, 1.720 |
| Y | -2.233, 48.375 |
| Z | -115.016, -85.667, -21.844 |

![Case 3 - X30 Z15 MRI projections](results/Case-4-rx30_rz15.png)

**Figure 3.** Original and smoothed MRI signals,
detected peaks, and predicted marker positions after
successive rotations about the X and Z axes.

The X-axis projection contains two detected peaks.
The theoretical X-coordinates of M1 and M3 are
separated by approximately 0.855 mm, producing an
overlapping marker response.

The Y-axis projection also contains two detected
peaks because M1 and M3 have nearby projected
Y-coordinates.

The Z-axis projection contains three distinguishable
peaks corresponding to the three markers.

This configuration presents the most challenging
marker association problem because overlapping
projections occur along both X and Y.

Rigid geometry matching alone produced four equally
optimal candidates with a minimum geometry error of
approximately 0.492 mm.

Orientation-assisted association selected the configuration
consistent with the expected marker identities, with a
geometry error of approximately 1.309 mm.

Although the selected candidate has a larger geometry
error, it provides a more appropriate marker association
under the stated orientation assumption.

M3 experiences the largest individual localization
error across the four datasets because of the combined
uncertainty in its X and Y coordinates.

| Metric | Result |
|--------|-------:|
| Total candidates | 216 |
| Equally optimal geometry candidates | 4 |
| Plausible candidates | 12 |
| Geometry RMS error | 1.309 mm |
| Orientation RMS error | 7.013 degrees |
| Mean MLE | 2.541 mm |
| RMS MLE | 2.783 mm |
| Maximum MLE | 4.115 mm |

### 7.5 Case 4 - Home Rotation X30 Y30

| Marker | Predicted (X,Y,Z) | Localized (X,Y,Z) | MLE |
|--------|-------------------|-------------------|----:|
| M1 | (-58.301,-1.962,-100.981) | (-56.820,-2.137,-99.293) | 2.253 |
| M2 | (-43.301,50.000,-75.000) | (-41.838,49.695,-74.317) | 1.643 |
| M3 | (-11.160,1.340,-19.330) | (-11.939,-2.137,-18.779) | 3.605 |

Detected projection peaks:

| Axis | Detected Positions (mm) |
|------|-------------------------|
| X | -56.820, -41.838, -11.939 |
| Y | -2.137, 49.695 |
| Z | -99.293, -74.317, -18.779 |

![Case 4 - X30 Y30 MRI projections](results/Case-3-rx30_ry30.png)

**Figure 4.** Original and smoothed MRI signals,
detected peaks, and predicted marker positions after
successive rotations about the X and Y axes.

The X-axis projection contains three distinguishable
peaks because rotation about the Y-axis produces
different X-coordinates for the three markers.

The Y-axis projection contains two detected peaks
because the Y-coordinates of M1 and M3 remain close
following the rotation.

The Z-axis projection contains three distinguishable
peaks.

The detected peaks are generally close to the predicted
positions, although small offsets are visible along
the X and Z axes.

As in the X30 configuration, the overlapping Y-axis
projection introduces additional localization uncertainty
for M3.

| Metric | Result |
|--------|-------:|
| Total candidates | 216 |
| Equally optimal geometry candidates | 2 |
| Plausible candidates | 2 |
| Geometry RMS error | 1.415 mm |
| Orientation RMS error | 7.128 degrees |
| Mean MLE | 2.501 mm |
| RMS MLE | 2.632 mm |
| Maximum MLE | 3.605 mm |

## 8. Discussion

### 8.1 Summary of Localization Accuracy

| Configuration | Mean MLE (mm) | RMS MLE (mm) | Maximum MLE (mm) |
|---------------|--------------:|-------------:|-----------------:|
| Ideal Home | 1.694 | 1.697 | 1.759 |
| X30 | 2.558 | 2.743 | 3.930 |
| X30 Z15 | 2.541 | 2.783 | 4.115 |
| X30 Y30 | 2.501 | 2.632 | 3.605 |

The individual marker localization errors range from
1.481 mm to 4.115 mm.

The ideal home configuration produced the lowest
mean, RMS, and maximum localization errors.

The X30 Z15 configuration produced the largest RMS
and maximum localization errors.

### 8.2 Effect of Signal Smoothing

The four validation figures demonstrate that weighted
signal smoothing reduces short-scale background
fluctuations while retaining the principal marker peaks.

This facilitates peak detection in the presence of
signal noise.

However, smoothing does not eliminate systematic
coordinate offsets or separate all overlapping
marker responses.

### 8.3 Effect of Nonuniform Coil Sensitivity

The validation figures show that different markers
produce different peak amplitudes despite having
identical physical dimensions.

Consequently, selecting only the strongest peaks
or identifying markers according to signal amplitude
would be unreliable.

The adaptive threshold allows weaker marker peaks
to be detected, including the third Z-axis peak in
the X30 configuration.

### 8.4 Effect of Overlapping Projections

M3 exhibited the largest localization error in all
three rotated configurations.

This is primarily associated with its overlapping
Y-axis projection with M1.

The X30 Z15 configuration additionally contains
overlapping X-axis projections.

The current implementation handles these overlaps
by permitting shared projection coordinates during
candidate generation.

Although this permits marker association, it does
not recover the individual coordinates hidden within
an overlapping peak.

This explains why correct marker association does
not necessarily result in exact marker localization.

### 8.5 Effectiveness of Ambiguity Resolution

The results demonstrate that rigid geometry matching
alone is insufficient to uniquely resolve marker
association for the supplied datasets.

Orientation-assisted association provides an additional
criterion for distinguishing geometrically plausible
configurations.

In particular, it resolves the incorrect association
initially obtained for the X30 Z15 dataset.

The orientation priors are approximate and scenario-derived.
Therefore, these results establish the effectiveness of
the method under the stated orientation assumptions,
rather than its ability to uniquely reconstruct arbitrary
robot configurations without additional information.

### 8.6 Relationship to Targeting Error

Marker localization error (MLE) measures the discrepancy
between an estimated marker position and its true
or predicted position.

Target registration error (TRE) measures the discrepancy
at a target following registration.

These quantities are not equivalent.

The marker localization errors obtained in Q6 cannot
directly establish whether the maximum allowable
TRE of 3 mm derived in Q4 is satisfied.

The propagation of marker localization uncertainty
into target registration error is investigated in Q7.

## 9. Software Implementation

The implementation is organized as follows:

- marker_localization.py: CSV loading, signal smoothing,
  peak detection, sub-sample coordinate estimation,
  candidate generation, geometry matching, and
  orientation-assisted ambiguity resolution.

- examples.py: theoretical marker calculations,
  approximate orientation priors, numerical validation,
  and MRI projection figures.

- test_marker_localization.py: automated unit tests.

- data/: original MRI frequency-encoded CSV files.

- results/: generated numerical validation output
  and MRI projection figures.

The known marker coordinates are imported from the
Part A registration module to maintain consistency
across the software components.

### 9.1 Run the Examples

From the repository root:

```bash
python -m marker_localization.examples
```

The program reports:

- Detected projection peaks.
- Predicted marker positions.
- Localized marker positions.
- Individual marker localization errors.
- Candidate and ambiguity statistics.
- Geometry and orientation RMS errors.
- Mean, RMS, and maximum marker localization errors.

The program also generates four MRI projection
figures in the results directory.

### 9.2 Save Numerical Validation Results

Using PowerShell:

```powershell
python -m marker_localization.examples | Out-File -Encoding utf8 marker_localization/results/validation.txt
```

### 9.3 Run Module Unit Tests

```bash
python -m unittest marker_localization.test_marker_localization -v
```

### 9.4 Run Full Repository Tests

```bash
python -m unittest discover -v
```

## 10. Software Validation

The automated unit tests verify:

| Test | Purpose | Result |
|------|---------|--------|
| CSV loading | Verify signal dimensions and normalization | PASS |
| Constant signal smoothing | Verify preservation of constant signals | PASS |
| Peak centre estimation | Verify quadratic interpolation | PASS |
| Synthetic peak detection | Detect separated synthetic peaks | PASS |
| Reference marker distances | Verify rigid marker geometry | PASS |
| Overlapping assignments | Verify shared projection coordinates | PASS |
| Ideal marker association | Recover exact ideal marker geometry | PASS |
| Orientation error | Verify matching orientation consistency | PASS |
| Projection peak counts | Verify peak counts for all four datasets | PASS |
| Geometry ambiguity | Verify equally optimal candidates | PASS |
| Orientation-assisted association | Resolve the X30 Z15 association | PASS |
| All-case localization | Verify observed regression limits | PASS |

Actual module test results:

```text
Ran 12 tests in 0.187s

OK
```

Actual full repository test results:

```text
Ran 37 tests in 0.694s

OK
```

All 12 marker localization tests and all 37 repository
tests passed successfully.

The full repository test suite confirms that the
marker localization implementation did not introduce
detected regressions in the previously implemented
software components.

The maximum MLE threshold of 4.5 mm and geometry
error threshold of 2 mm used in the regression tests
are based on the observed dataset results.

These thresholds are software regression criteria,
not assignment-specified accuracy requirements or
clinical safety requirements.

All four generated MRI projection figures were also
visually inspected to verify their consistency with
the numerical peak detection results.

The complete numerical validation output is available
in [validation.txt](results/validation.txt).

## 11. Limitations

- MRI noise and 1 mm spatial sampling introduce
  marker localization uncertainty.

- Sub-sample interpolation improves coordinate
  estimation resolution but does not guarantee
  sub-millimetre accuracy.

- Overlapping projections can prevent individual
  marker coordinates from being distinguished.

- Shared coordinate assignments handle overlapping
  peaks without explicitly separating their individual
  signal contributions.

- Nonuniform receiving coil sensitivity prevents
  reliable marker identification using amplitude alone.

- Pairwise distance matching cannot uniquely resolve
  reflected marker configurations.

- Orientation-assisted association requires approximate
  robot orientation information.

- The orientation priors used during validation are
  scenario-derived rather than independently measured.

- The peak detection threshold, minimum peak separation,
  and geometry tolerance were evaluated using the four
  supplied datasets. Generalization to unseen datasets
  has not been established.

- The implementation has not been benchmarked for
  real-time operation on an MRI scanner.

- Marker localization accuracy alone cannot establish
  whether the maximum allowable target registration
  error is satisfied.

## 12. Conclusion

A marker localization method was implemented using
MRI frequency-encoded signals acquired independently
along three orthogonal axes. The method combines weighted signal smoothing,
adaptive peak detection, quadratic peak interpolation,
rigid geometry matching, and orientation-assisted
marker association. Overlapping projections are handled by allowing
multiple markers to share detected projection
coordinates. Geometric ambiguity is addressed by comparing
candidate marker configurations with an approximate
robot orientation. All four supplied ground-truth configurations were
evaluated using numerical marker comparisons and
MRI projection figures. The mean localization errors ranged from 1.694 mm
to 2.558 mm, while the maximum individual marker
localization error was 4.115 mm. The results demonstrate the feasibility of the
implemented orientation-assisted localization method
under the stated assumptions, while identifying
the residual uncertainty associated with overlapping
projections. All 12 marker localization unit tests and all 37
repository unit tests passed successfully.
