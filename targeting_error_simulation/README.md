
# Q7 - Targeting Error Simulation

## 1. Geometry and Assumptions

In practice, MRI marker localization is subject to uncertainty. Errors in the localized marker positions propagate through the MRI-to-robot registration process, resulting in spatially varying target registration errors (TRE) across the robot's workspace.

The prostate workspace is modelled as the spherical volume established in Q2.

| Parameter | Value |
|---|---|
| Prostate radius | 30 mm |
| Prostate centre | (0, -55, 50) mm |
| Number of registration markers | 3 |
| Maximum allowable TRE | 3 mm |

The reference marker positions established in Q1 are:

| Marker | X (mm) | Y (mm) | Z (mm) |
|---|---:|---:|---:|
| M1 | 0 | -60 | -100 |
| M2 | 0 | 0 | -100 |
| M3 | 0 | -10 | -20 |

The spherical workspace is defined by:

$$
x^2+(y+55)^2+(z-50)^2\leq 30^2
$$

The analysis assumes:

- The true MRI and robot home coordinate frames are coincident.
- The reference robot marker positions are known exactly.
- Marker localization errors are independent and identically distributed.
- Localization errors follow a zero-mean isotropic Gaussian distribution.
- The robot's kinematics and needle positioning are ideal.
- Marker localization uncertainty is the only source of targeting error.

The maximum allowable TRE of 3 mm is obtained directly from the Q4 maximum targeting error module.

## 2. Analytical Target Registration Error Model

Marker localization errors introduce uncertainty into both the rotational and translational components of the estimated rigid registration transformation.

Consequently, the resulting TRE depends on the position of the target relative to the registration marker configuration.

### 2.1 Marker Centroid

Let $M_i$ represent the position of marker $i$, and let $N$ represent the number of registration markers.

The marker centroid is calculated as:

$$
\bar{M}=\frac{1}{N}\sum_{i=1}^{N}M_i
$$

For the three reference markers:

$$
\bar{M}=\frac{1}{3}\begin{bmatrix}0+0+0\\-60+0-10\\-100-100-20\end{bmatrix}
$$

Therefore:

$$
\bar{M}=\begin{bmatrix}0\\-23.333333\\-73.333333\end{bmatrix}\text{ mm}
$$

### 2.2 Marker Scatter Matrix

The centred marker positions are defined as:

$$
q_i=M_i-\bar{M}
$$

The marker scatter matrix is calculated as:

$$
S=\sum_{i=1}^{N}q_iq_i^T
$$

Eigenvalue decomposition of the scatter matrix gives:

$$
S=V\Lambda V^T
$$

where:

- $V$ contains the orthonormal principal axes of the marker configuration.
- $\Lambda$ contains the corresponding eigenvalues.
- $\lambda_k$ is the eigenvalue associated with principal axis $k$.

The rotational information matrix is:

$$
J=\mathrm{tr}(S)I-S
$$

For small independent isotropic Gaussian marker errors, the approximate covariance of the rotational registration error is:

$$
\mathrm{Cov}(\delta\omega)\approx\sigma^2J^{-1}
$$

The covariance of the translational error at the marker centroid is:

$$
\mathrm{Cov}(\delta t)=\frac{\sigma^2}{N}I
$$

### 2.3 Spatial TRE Amplification

Let $T$ represent a target position within the prostate workspace.

The target position relative to the marker centroid is:

$$
r=T-\bar{M}
$$

Let $v_k$ represent the unit vector corresponding to principal axis $k$.

The squared perpendicular distance between the target and principal axis $k$ is:

$$
d_k^2(T)=\|r\|_2^2-(r^Tv_k)^2
$$

The sum of squared perpendicular marker distances from principal axis $k$ is:

$$
D_k=\mathrm{tr}(S)-\lambda_k
$$

Under the small-error approximation, the expected squared TRE is:

$$
\mathbb{E}[TRE^2(T)]\approx\sigma^2\left(\frac{3}{N}+\sum_{k=1}^{3}\frac{d_k^2(T)}{D_k}\right)
$$

The dimensionless RMS TRE amplification factor is therefore:

$$
A(T)=\sqrt{\frac{3}{N}+\sum_{k=1}^{3}\frac{d_k^2(T)}{D_k}}
$$

The predicted RMS TRE at target $T$ is:

$$
TRE_{\mathrm{RMS}}(T)\approx\sigma A(T)
$$

This equation accounts for both translational and rotational registration uncertainty.

The amplification factor depends on the spatial relationship between the target and the marker configuration. Therefore, the best and worst target locations cannot generally be determined using only their Euclidean distances from the marker centroid.

## 3. Best and Worst Target Locations

### 3.1 Workspace Search

The best target location is defined as the position within the prostate workspace that minimizes the analytical RMS TRE amplification factor.

The worst target location is defined as the position that maximizes the same amplification factor.

The optimization objectives are:

$$
T_{\mathrm{best}}=\mathrm{argmin}_{T\in W}A(T)
$$

$$
T_{\mathrm{worst}}=\mathrm{argmax}_{T\in W}A(T)
$$

where $W$ represents the spherical prostate workspace.

A Cartesian grid with a spacing of 1 mm was generated throughout the prostate volume.

Only points satisfying the spherical workspace constraint were retained.

A total of 113,081 valid workspace positions were evaluated.

The analytical amplification factor was calculated at every sampled position. The positions with the smallest and largest amplification factors were selected as the initial best and worst targets.

A local numerical refinement procedure was subsequently applied using 26 search directions and progressively smaller step sizes.

Candidate positions outside the prostate were projected onto the spherical boundary.

The refinement continued until the search step became smaller than 0.001 mm.

This procedure provides numerical approximations of the continuous workspace extrema.

### 3.2 Calculated Target Locations

| Parameter | Best target | Worst target |
|---|---:|---:|
| X (mm) | 0.000 | 0.000 |
| Y (mm) | -39.974 | -73.889 |
| Z (mm) | 24.034 | 73.307 |
| RMS TRE amplification | 2.386569 | 3.750272 |
| Inside prostate workspace | Yes | Yes |

Both calculated target locations lie approximately on the prostate boundary.

The predicted RMS TRE at the best target is:

$$
TRE_{\mathrm{RMS,best}}\approx2.386569\sigma
$$

The predicted RMS TRE at the worst target is:

$$
TRE_{\mathrm{RMS,worst}}\approx3.750272\sigma
$$

The ratio between the worst and best amplification factors is:

$$
\frac{A(T_{\mathrm{worst}})}{A(T_{\mathrm{best}})}=\frac{3.750272}{2.386569}\approx1.5714
$$

Therefore, the worst target is approximately 57.14% more sensitive to marker localization uncertainty than the best target according to the analytical RMS TRE model.

### 3.3 Spatial Distribution of TRE Amplification

![Spatial distribution of RMS TRE amplification](results/workspace_sensitivity.png)

**Figure 1.** Spatial distribution of the analytical RMS TRE amplification factor in the X = 0 mm cross-section of the prostate workspace.

The green star identifies the best target, while the red star identifies the worst target.

The figure demonstrates that registration uncertainty is amplified differently across the prostate workspace.

The best target lies in a region of lower sensitivity to rotational registration errors, while the worst target lies in a region of higher sensitivity.

Although the figure displays a two-dimensional cross-section, the initial workspace search evaluated the full three-dimensional spherical volume.

## 4. Gaussian Marker Localization Error

The localization error associated with each marker is modelled as an independent three-dimensional Gaussian random vector:

$$
\epsilon_i\sim\mathcal{N}(0,\sigma^2I_3)
$$

where $\sigma$ is the standard deviation of the localization error along each Cartesian coordinate.

The simulated MRI marker position is:

$$
\tilde{M}_i=M_i+\epsilon_i
$$

Equivalently:

$$
\tilde{M}_i=\begin{bmatrix}x_i+\epsilon_{ix}\\y_i+\epsilon_{iy}\\z_i+\epsilon_{iz}\end{bmatrix}
$$

where the three coordinate errors are independently distributed as:

$$
\epsilon_{ix},\epsilon_{iy},\epsilon_{iz}\sim\mathcal{N}(0,\sigma^2)
$$

The Euclidean marker localization error is:

$$
MLE_i=\|\epsilon_i\|_2
$$

The expected squared Euclidean localization error is:

$$
\mathbb{E}[MLE_i^2]=3\sigma^2
$$

Therefore, the theoretical RMS marker localization error is:

$$
MLE_{\mathrm{RMS}}=\sqrt{3}\sigma
$$

The per-coordinate standard deviation and the three-dimensional RMS localization error are reported separately because they represent different measures of marker localization uncertainty.

## 5. Monte Carlo Target Registration Error Simulation

For each Gaussian noise level, 10,000 Monte Carlo trials were performed.

In each trial:

1. Independent Gaussian localization errors were generated for the three reference markers.
2. The errors were added to the true MRI marker positions.
3. The noisy marker positions were supplied to the Q1 rigid registration function.
4. The estimated MRI-to-robot transformation was calculated.
5. The best and worst target positions were transformed using the estimated transformation.
6. The Euclidean targeting error was calculated for each target.

Let the estimated registration transformation be:

$$
\hat{H}=\begin{bmatrix}\hat{R}&\hat{t}\\0&1\end{bmatrix}
$$

The estimated target position in the robot coordinate frame is:

$$
\hat{T}=\hat{R}T+\hat{t}
$$

Because the true MRI and robot home coordinate frames are assumed coincident, the true target position remains $T$.

The TRE for each trial is calculated as:

$$
TRE=\|\hat{T}-T\|_2
$$

The existing Q1 registration implementation is reused without modification.

This ensures that the simulation propagates marker localization errors through the same rigid registration algorithm used by the robot system.

### 5.1 Simulation Parameters

| Parameter | Value |
|---|---:|
| Monte Carlo trials per noise level | 10,000 |
| Random seed | 42 |
| Initial Gaussian standard deviation | 0.00 mm |
| Final Gaussian standard deviation | 5.00 mm |
| Initial sweep increment | 0.10 mm |
| Number of initial noise levels | 51 |
| Threshold refinement increment | 0.01 mm |
| Maximum allowable TRE | 3.00 mm |
| Acceptance percentile | 95th |

A total of 510,000 rigid registration trials were performed during the initial Gaussian sweep, followed by additional trials during threshold refinement.

The same standard Gaussian samples were scaled and reused at each noise level to improve reproducibility and reduce variability when comparing different values of $\sigma$.

The same estimated registration transformation was applied to both targets within each trial.

### 5.2 Statistical Measures

For each target and noise level, the following statistical measures were calculated:

- Mean TRE.
- RMS TRE.
- Standard deviation of TRE.
- 95th-percentile TRE.
- Maximum observed TRE.
- Percentage of trials satisfying the maximum allowable TRE.

For $K$ Monte Carlo trials, the mean TRE is:

$$
TRE_{\mathrm{mean}}=\frac{1}{K}\sum_{j=1}^{K}TRE_j
$$

The RMS TRE is:

$$
TRE_{\mathrm{RMS}}=\sqrt{\frac{1}{K}\sum_{j=1}^{K}TRE_j^2}
$$

The successful targeting percentage is:

$$
P_{\mathrm{success}}=\frac{\sum_{j=1}^{K}\mathbf{1}(TRE_j\leq TRE_{\max})}{K}\times100
$$

where $\mathbf{1}$ is the indicator function.

## 6. Maximum Allowable Target Registration Error

In Q4, the laser ablation zone and cancer lesion were modelled as ideal spheres.

The ablation zone radius is:

$$
R_a=\frac{12}{2}=6\text{ mm}
$$

The lesion radius is:

$$
R_l=\frac{6}{2}=3\text{ mm}
$$

Complete lesion coverage requires:

$$
TRE+R_l\leq R_a
$$

Therefore:

$$
TRE_{\max}=R_a-R_l
$$

$$
TRE_{\max}=6-3=3\text{ mm}
$$

The maximum allowable TRE is obtained directly from the reusable `maximum_tre()` function implemented and validated in Q4.

At exactly 3 mm, the lesion remains completely covered and is internally tangent to the ablation zone.

Targeting errors greater than 3 mm result in incomplete geometric lesion coverage.

### 6.1 Statistical Acceptance Criterion

Gaussian localization errors are theoretically unbounded.

Consequently, a nonzero Gaussian standard deviation cannot provide an absolute guarantee that every targeting error will remain below 3 mm.

For this simulation, the 95th-percentile TRE was selected as the statistical acceptance criterion:

$$
TRE_{95}(\sigma)\leq TRE_{\max}
$$

Therefore:

$$
TRE_{95}(\sigma)\leq3\text{ mm}
$$

This criterion requires approximately 95% or more of the simulated targeting errors to satisfy the geometric lesion coverage condition.

The empirical success percentage is also reported to verify the observed proportion of successful trials.

The 3 mm threshold is derived from Q4, whereas the 95th-percentile criterion is a methodological choice for evaluating Gaussian uncertainty in Q7.

## 7. Gaussian Error Sweep Results

The Gaussian standard deviation was progressively increased from 0 mm to 5 mm in increments of 0.1 mm.

Selected numerical results are presented below.

| Sigma (mm) | Best RMS TRE (mm) | Worst RMS TRE (mm) | Best P95 TRE (mm) | Worst P95 TRE (mm) | Best Success (%) | Worst Success (%) |
|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 0.000 | 0.000 | 0.000 | 0.000 | 100.00 | 100.00 |
| 0.10 | 0.240 | 0.378 | 0.412 | 0.664 | 100.00 | 100.00 |
| 0.20 | 0.480 | 0.755 | 0.824 | 1.327 | 100.00 | 100.00 |
| 0.30 | 0.720 | 1.133 | 1.236 | 1.990 | 100.00 | 99.72 |
| 0.40 | 0.959 | 1.511 | 1.648 | 2.655 | 99.99 | 97.54 |
| 0.50 | 1.199 | 1.889 | 2.060 | 3.320 | 99.70 | 91.71 |
| 0.60 | 1.439 | 2.266 | 2.473 | 3.984 | 98.64 | 83.10 |
| 0.70 | 1.679 | 2.644 | 2.884 | 4.650 | 95.86 | 73.82 |
| 0.80 | 1.919 | 3.022 | 3.297 | 5.319 | 91.86 | 64.19 |
| 1.00 | 2.399 | 3.778 | 4.123 | 6.655 | 80.08 | 48.80 |
| 2.00 | 4.799 | 7.559 | 8.252 | 13.322 | 30.93 | 13.89 |
| 3.00 | 7.203 | 11.348 | 12.419 | 20.091 | 12.47 | 5.69 |
| 4.00 | 9.610 | 15.146 | 16.640 | 26.865 | 6.26 | 2.72 |
| 5.00 | 12.024 | 18.957 | 20.970 | 33.636 | 3.41 | 1.52 |

The complete numerical results for all 51 initial noise levels are available in `results/sigma_sweep.csv`.

### 7.1 TRE as a Function of Gaussian Uncertainty

![Target registration error versus marker localization uncertainty](results/tre_vs_sigma.png)

**Figure 2.** RMS and 95th-percentile TRE at the best and worst target locations as functions of Gaussian marker localization uncertainty.

The horizontal red line represents the maximum allowable TRE of 3 mm established in Q4.

Both RMS and 95th-percentile TRE increase approximately linearly with increasing marker localization uncertainty over the evaluated range.

The worst target consistently produces greater targeting errors than the best target.

The 95th-percentile TRE exceeds the allowable threshold at smaller values of $\sigma$ for the worst target.

## 8. Maximum Tolerable Marker Localization Error

The initial Gaussian sweep identified the intervals containing the first threshold crossing for each target.

| Target | Last passing sigma (mm) | First failing sigma (mm) |
|---|---:|---:|
| Best | 0.70 | 0.80 |
| Worst | 0.40 | 0.50 |

These intervals were subsequently evaluated using a finer Gaussian standard deviation increment of 0.01 mm.

The maximum tolerable standard deviation was defined as the last evaluated value of $\sigma$ satisfying:

$$
TRE_{95}(\sigma)\leq3\text{ mm}
$$

### 8.1 Best Target

The refined maximum tolerable Gaussian standard deviation at the best target is:

$$
\sigma_{\max,\mathrm{best}}=0.720\text{ mm}
$$

The corresponding theoretical RMS marker localization error is:

$$
MLE_{\mathrm{RMS,best}}=\sqrt{3}(0.720)
$$

$$
MLE_{\mathrm{RMS,best}}\approx1.247\text{ mm}
$$

At this uncertainty level:

- The 95th-percentile TRE is 2.966 mm.
- The successful targeting percentage is 95.32%.
- The first failing standard deviation is 0.730 mm.
- The first failing 95th-percentile TRE is 3.008 mm.

### 8.2 Worst Target

The refined maximum tolerable Gaussian standard deviation at the worst target is:

$$
\sigma_{\max,\mathrm{worst}}=0.450\text{ mm}
$$

The corresponding theoretical RMS marker localization error is:

$$
MLE_{\mathrm{RMS,worst}}=\sqrt{3}(0.450)
$$

$$
MLE_{\mathrm{RMS,worst}}\approx0.779\text{ mm}
$$

At this uncertainty level:

- The 95th-percentile TRE is 2.986 mm.
- The successful targeting percentage is 95.10%.
- The first failing standard deviation is 0.460 mm.
- The first failing 95th-percentile TRE is 3.053 mm.

### 8.3 Comparison of Maximum Tolerable Uncertainty

| Parameter | Best target | Worst target |
|---|---:|---:|
| Maximum tolerable sigma (mm) | 0.720 | 0.450 |
| Corresponding RMS MLE (mm) | 1.247 | 0.779 |
| P95 TRE at maximum sigma (mm) | 2.966 | 2.986 |
| Successful targeting (%) | 95.32 | 95.10 |
| First failing sigma (mm) | 0.730 | 0.460 |
| First failing P95 TRE (mm) | 3.008 | 3.053 |

![Maximum tolerable marker localization uncertainty](results/mle_tolerance.png)

**Figure 3.** Refined maximum tolerable marker localization uncertainty at the best and worst target locations using the 95th-percentile TRE acceptance criterion.

The worst target tolerates less marker localization uncertainty than the best target.

The relative reduction in tolerable standard deviation is:

$$
\frac{0.720-0.450}{0.720}\times100=37.5\%
$$

Therefore, the worst target tolerates 37.5% less Gaussian marker localization uncertainty than the best target.

### 8.4 Combined Maximum Tolerable MLE

To satisfy the targeting error requirement at both evaluated target locations, the smaller of the two calculated tolerances is selected:

$$
\sigma_{\max}=\min(\sigma_{\max,\mathrm{best}},\sigma_{\max,\mathrm{worst}})
$$

$$
\sigma_{\max}=\min(0.720,0.450)
$$

$$
\boxed{\sigma_{\max}=0.450\text{ mm}}
$$

The corresponding theoretical RMS marker localization error is:

$$
MLE_{\mathrm{RMS}}=\sqrt{3}(0.450)
$$

$$
\boxed{MLE_{\mathrm{RMS}}=0.779\text{ mm}}
$$

The maximum tolerable per-coordinate Gaussian standard deviation is therefore 0.450 mm for the two evaluated target locations under the selected statistical acceptance criterion.

The result is an empirical estimate at the selected refinement resolution of 0.01 mm.

The refined numerical results are available in `results/mle_tolerance.csv`.

## 9. Software Implementation

The targeting error simulation module reuses the existing implementations from Q1, Q2 and Q4.

| Module | Reused functionality |
|---|---|
| `mri_to_robot_transform` | Reference marker positions, rigid registration and point transformation |
| `workspace` | Prostate centre and radius |
| `maximum_targeting_error` | Maximum allowable TRE |

The implementation provides the following reusable functions:

| Function | Description |
|---|---|
| `marker_geometry()` | Calculates the marker centroid and principal axes. |
| `error_amplification()` | Calculates analytical RMS TRE amplification. |
| `sample_workspace()` | Generates valid prostate workspace grid points. |
| `is_inside_workspace()` | Checks whether a target lies inside the prostate. |
| `refine_target()` | Refines the estimated workspace extrema. |
| `find_best_worst_targets()` | Identifies the best and worst target locations. |
| `generate_standard_noise()` | Generates independent Gaussian marker localization errors. |
| `simulate_tre()` | Propagates marker errors through rigid registration. |
| `tre_statistics()` | Calculates statistical TRE measures. |
| `evaluate_sigma()` | Evaluates targeting errors at a specified noise level. |
| `sigma_sweep()` | Performs the progressive Gaussian error sweep. |
| `find_maximum_sigma()` | Identifies the initial uncertainty threshold crossing. |
| `refine_maximum_sigma()` | Refines the maximum tolerable Gaussian uncertainty. |

The implementation validates inputs and rejects invalid target coordinates, negative or nonfinite Gaussian standard deviations, invalid grid spacing, invalid trial counts and invalid TRE values.

NumPy is used for numerical calculations and Matplotlib is used for visualization.

No additional Python dependencies are required.

## 10. Running the Unit Tests

From the repository root, run:

```powershell
python -m unittest targeting_error_simulation.test_targeting_error_simulation -v
```

The unit tests verify:

- The maximum allowable TRE of 3 mm obtained from Q4.
- The analytical marker centroid.
- Orthonormal principal axes and positive rotational information denominators.
- The analytical amplification factor at the marker centroid.
- Workspace grid size and validity.
- Workspace membership conditions.
- Validity of the calculated best and worst targets.
- Expected analytical amplification factors.
- Refined extrema relative to all sampled workspace positions.
- Gaussian noise dimensions, mean and standard deviation.
- Reproducibility of Gaussian noise.
- Negligible TRE under perfect marker localization.
- Agreement between analytical and Monte Carlo RMS TRE.
- Statistical TRE calculations.
- Conversion between Gaussian standard deviation and RMS MLE.
- Progressive Gaussian error sweep.
- Maximum tolerable uncertainty threshold detection.
- Acceptance of TRE equal to 3 mm.
- Threshold refinement.
- Rejection of invalid inputs.

To execute the complete repository test suite, run:

```powershell
python -m unittest discover -v
```

## 11. Running the Validation Example

From the repository root, run:

```powershell
python -m targeting_error_simulation.examples
```

The example performs the complete workspace search, Gaussian error sweep, uncertainty threshold refinement and visualization.

The generated results are stored in the `results/` directory.

| File | Description |
|---|---|
| `sigma_sweep.csv` | Complete numerical results for the Gaussian error sweep. |
| `mle_tolerance.csv` | Refined maximum tolerable uncertainty results. |
| `tre_vs_sigma.png` | RMS and 95th-percentile TRE versus Gaussian uncertainty. |
| `mle_tolerance.png` | Detailed visualization of the uncertainty threshold crossings. |
| `workspace_sensitivity.png` | Spatial distribution of analytical RMS TRE amplification. |
| `validation.txt` | Recorded numerical experiment and automated test results. |

## 12. Validation Results

### 12.1 Perfect Marker Localization

The simulation was first evaluated using a Gaussian standard deviation of 0 mm.

| Metric | Best target | Worst target |
|---|---:|---:|
| Mean TRE (mm) | 1.913e-14 | 3.178e-14 |
| RMS TRE (mm) | 1.913e-14 | 3.178e-14 |
| P95 TRE (mm) | 1.913e-14 | 3.178e-14 |
| Successful targeting (%) | 100.00 | 100.00 |

The negligible nonzero TRE values are attributable to floating-point numerical precision.

This confirms that perfect marker localization produces effectively zero targeting error.

### 12.2 Analytical and Monte Carlo Comparison

The simulation was subsequently evaluated using a Gaussian standard deviation of 1 mm and 10,000 Monte Carlo trials.

| Metric | Best target | Worst target |
|---|---:|---:|
| Analytical RMS TRE (mm) | 2.386569 | 3.750272 |
| Simulated RMS TRE (mm) | 2.398958 | 3.777938 |
| Relative difference (%) | 0.52 | 0.74 |
| Simulated mean TRE (mm) | 2.147369 | 3.335697 |
| Simulated P95 TRE (mm) | 4.123211 | 6.654888 |
| Successful targeting (%) | 80.08 | 48.80 |

The simulated RMS TRE differs from the analytical prediction by less than 1% at both evaluated target locations.

This supports the analytical error amplification model and the implementation of Gaussian error propagation through rigid registration.

### 12.3 Automated Unit Test Results

All 20 Q7 unit tests passed successfully in the initial execution in 3.830 seconds.

| Test Category | Tests Passed |
|---|---:|
| Maximum allowable TRE | 1/1 |
| Analytical marker geometry | 3/3 |
| Workspace sampling | 2/2 |
| Best and worst target locations | 3/3 |
| Gaussian noise generation | 2/2 |
| Monte Carlo TRE simulation | 2/2 |
| Statistical TRE calculations | 2/2 |
| Gaussian error sweep | 1/1 |
| Maximum tolerable uncertainty | 3/3 |
| Invalid input handling | 1/1 |
| Total | 20/20 |

The complete repository test suite also passed successfully.

The final recorded integration test execution completed all 57 tests in 4.377 seconds.

### 12.4 Validation Summary

| Validation Metric | Result |
|---|---|
| Workspace grid points evaluated | 113,081 |
| Best target inside workspace | PASS |
| Worst target inside workspace | PASS |
| Perfect marker localization | PASS |
| Analytical and Monte Carlo agreement | PASS |
| Initial Gaussian noise levels evaluated | 51 |
| Monte Carlo trials per noise level | 10,000 |
| Maximum allowable TRE | 3.000 mm |
| Best target maximum sigma | 0.720 mm |
| Worst target maximum sigma | 0.450 mm |
| Combined maximum sigma | 0.450 mm |
| Corresponding RMS MLE | 0.779 mm |
| Q7 unit tests passed | 20/20 |
| Complete repository tests passed | 57/57 |
| Overall software validation | PASS |

## 13. Discussion

The simulation demonstrates that marker localization uncertainty produces spatially varying targeting errors throughout the prostate workspace.

The analytical RMS TRE amplification factor at the worst target is approximately 57.14% greater than at the best target.

This difference arises from the spatial relationship between the target and the registration marker configuration. Rotational registration errors produce different displacement magnitudes depending on the target position relative to the marker centroid and principal axes.

The Monte Carlo simulation supports the analytical predictions, with less than 1% relative difference between the predicted and simulated RMS TRE at a Gaussian standard deviation of 1 mm.

Both RMS and 95th-percentile TRE increase approximately linearly with Gaussian marker localization uncertainty over the tested range.

However, the worst target reaches the maximum allowable TRE at a smaller Gaussian standard deviation.

The best target tolerates a standard deviation of 0.720 mm, whereas the worst target tolerates only 0.450 mm.

The worst target therefore determines the conservative uncertainty tolerance for the two evaluated target locations.

At a Gaussian standard deviation of 0.450 mm, 95.10% of the simulated worst-target trials satisfy the complete geometric lesion coverage condition established in Q4.

These results demonstrate the importance of accounting for target-dependent registration uncertainty rather than assuming a uniform targeting error throughout the prostate.

## 14. Limitations

The analysis considers idealized marker localization and rigid registration uncertainty.

It does not account for:

- Tissue deformation or prostate motion.
- Needle deflection.
- Needle calibration uncertainty.
- Mechanical positioning errors.
- MRI geometric distortion.
- Target localization uncertainty.
- Correlated or anisotropic marker localization errors.
- Systematic marker localization biases.
- Variations in the size or shape of the laser ablation zone.

The Gaussian localization model assumes independent zero-mean errors with equal variance along each Cartesian coordinate.

Actual MRI marker localization errors may not satisfy these assumptions, particularly when marker projection peaks overlap, as observed in Q6.

The analytical TRE amplification model uses a small-error approximation.

The best and worst target locations are numerical approximations obtained from a finite three-dimensional workspace grid and local refinement. Continuous global optimality is not formally established.

Furthermore, the best and worst targets are selected using the analytical RMS TRE model rather than directly optimizing the 95th-percentile TRE throughout the workspace.

Consequently, the combined uncertainty tolerance applies to the two evaluated target locations and is not a formally established global 95th-percentile bound over the entire prostate volume.

The maximum tolerable Gaussian standard deviation is estimated using a finite Monte Carlo sample and a refinement increment of 0.01 mm.

Since Gaussian errors are theoretically unbounded, the calculated tolerance does not guarantee successful targeting in every trial.

Finally, the maximum allowable TRE of 3 mm is a geometric threshold derived from the ideal spherical lesion and ablation assumptions in Q4 rather than a clinically validated safety threshold.

## 15. Conclusion

The spatial dependence of target registration error was investigated using an analytical marker geometry model and Monte Carlo simulation of Gaussian marker localization uncertainty.

A total of 113,081 prostate workspace positions were evaluated, followed by local numerical refinement.

The estimated best target location was:

$$
T_{\mathrm{best}}=(0,-39.974,24.034)\text{ mm}
$$

The estimated worst target location was:

$$
T_{\mathrm{worst}}=(0,-73.889,73.307)\text{ mm}
$$

The corresponding analytical RMS TRE amplification factors were 2.386569 and 3.750272, respectively.

Using the maximum allowable TRE of 3 mm established in Q4 and the selected 95th-percentile acceptance criterion, the maximum tolerable Gaussian standard deviations were:

$$
\sigma_{\max,\mathrm{best}}=0.720\text{ mm}
$$

$$
\sigma_{\max,\mathrm{worst}}=0.450\text{ mm}
$$

The combined maximum tolerable Gaussian standard deviation for the two evaluated target locations is therefore:

$$
\boxed{\sigma_{\max}=0.450\text{ mm}}
$$

The corresponding theoretical RMS marker localization error is:

$$
\boxed{MLE_{\mathrm{RMS}}=0.779\text{ mm}}
$$

The results were verified through analytical calculations, Monte Carlo simulation, three visualizations, 20 Q7 unit tests and 57 complete repository tests.

The simulation demonstrates that marker localization accuracy is an important factor in achieving the required targeting accuracy and that tolerable localization uncertainty depends on the spatial position of the intended target.

Across the four Q6 datasets, the observed 3D RMS marker localization errors ranged from 1.697 to 2.783 mm. All four exceeded the estimated RMS marker localization tolerance of 0.779 mm obtained in Q7 under the assumption of independent, zero-mean Gaussian errors. However, overlapping marker projections in Q6 may introduce correlated errors and systematic biases that are not represented by the Gaussian simulation. Therefore, exceeding the estimated localization tolerance does not necessarily establish that the resulting TRE exceeds 3 mm. Further evaluation would require computing the registration transformations from the localized marker positions and comparing the resulting target positions against their ground-truth positions.
