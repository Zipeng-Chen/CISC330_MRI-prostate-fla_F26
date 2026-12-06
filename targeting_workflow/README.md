
# Q8 - Targeting Workflow

## 1. Objective

The objective of this task is to develop and validate an MRI-guided robotic targeting workflow for three prescribed lesion targets within a prostate phantom.

The workflow integrates MRI-to-robot registration, workspace analysis, inverse kinematics, forward kinematics, marker position prediction, and three-dimensional visualization.

The Sun Nuclear Model 053L prostate phantom is considered for the proposed experimental verification. The numerical implementation uses the idealized spherical prostate geometry established in Q2.

## 2. Experimental Geometry and Assumptions

The MRI coordinate frame and robot home coordinate frame are assumed to coincide at the beginning of the experiment.

The initial homogeneous transformation is therefore:

$$
H_0=I_4
$$

The robot starts in its home configuration:

$$
(t,\theta,d)=(0,0,0)
$$

The following geometric parameters are reused from Q2:

| Parameter | Value |
|---|---:|
| Prostate radius | 30 mm |
| Shaft radius | 15 mm |
| Rectal wall thickness | 10 mm |
| Needle angle | 45 degrees |
| Prostate centre | (0, -55, 50) mm |

The prostate workspace is represented by:

$$
x^2+(y+55)^2+(z-50)^2\leq900
$$

The three prescribed lesion targets are:

$$
T_1=(-10,-50,55)
$$

$$
T_2=(10,-60,55)
$$

$$
T_3=(10,-55,40)
$$

All coordinates are expressed in millimetres in the fixed MRI and robot home frame.

The reference registration marker positions are:

| Marker | X (mm) | Y (mm) | Z (mm) |
|---|---:|---:|---:|
| M1 | 0 | -60 | -100 |
| M2 | 0 | 0 | -100 |
| M3 | 0 | -10 | -20 |

The needle is assumed to follow an ideal straight trajectory at an angle of 45 degrees. Needle deflection and measurement uncertainty are not incorporated into the ideal numerical configurations.

## 3. Target-Specific Inverse Kinematics

The robot has three joint parameters:

- Longitudinal shaft translation, t.
- Axial shaft rotation, theta.
- Needle insertion distance, d.

For a target:

$$
T=(x,y,z)
$$

The radial distance from the shaft axis is:

$$
\rho=\sqrt{x^2+y^2}
$$

Using the inverse kinematics derived in Q3:

$$
t=z-\rho
$$

$$
\theta=\mathrm{atan2}(x,-y)
$$

$$
d=\sqrt{2}\rho
$$

The calculated rotation is converted from radians to degrees for the software implementation.

### 3.1 Target T1

$$
T_1=(-10,-50,55)
$$

$$
\rho_1=\sqrt{(-10)^2+(-50)^2}=50.990195
$$

$$
t_1=55-50.990195=4.009805\ \mathrm{mm}
$$

$$
\theta_1=\mathrm{atan2}(-10,50)=-11.309932^\circ
$$

$$
d_1=\sqrt{2}(50.990195)=72.111026\ \mathrm{mm}
$$

### 3.2 Target T2

$$
T_2=(10,-60,55)
$$

$$
\rho_2=\sqrt{10^2+(-60)^2}=60.827625
$$

$$
t_2=55-60.827625=-5.827625\ \mathrm{mm}
$$

$$
\theta_2=\mathrm{atan2}(10,60)=9.462322^\circ
$$

$$
d_2=\sqrt{2}(60.827625)=86.023253\ \mathrm{mm}
$$

### 3.3 Target T3

$$
T_3=(10,-55,40)
$$

$$
\rho_3=\sqrt{10^2+(-55)^2}=55.901699
$$

$$
t_3=40-55.901699=-15.901699\ \mathrm{mm}
$$

$$
\theta_3=\mathrm{atan2}(10,55)=10.304846^\circ
$$

$$
d_3=\sqrt{2}(55.901699)=79.056942\ \mathrm{mm}
$$

### 3.4 Calculated Joint Configurations

| Configuration | Translation (mm) | Rotation (degrees) | Insertion (mm) |
|---|---:|---:|---:|
| Home | 0.000000 | 0.000000 | 0.000000 |
| T1 | 4.009805 | -11.309932 | 72.111026 |
| T2 | -5.827625 | 9.462322 | 86.023253 |
| T3 | -15.901699 | 10.304846 | 79.056942 |

Each target-specific configuration is calculated independently relative to the robot home configuration.

## 4. Workspace Verification

The joint limits established in Q2 are:

| Joint parameter | Minimum | Maximum |
|---|---:|---:|
| Translation (mm) | -47.426407 | 37.426407 |
| Rotation (degrees) | -33.055731 | 33.055731 |
| Target insertion distance (mm) | 35.355339 | 120.208153 |

All three prescribed targets lie inside the spherical prostate workspace.

All three calculated target-specific joint configurations satisfy the established joint limits.

| Target | Inside workspace | Within joint limits |
|---|---|---|
| T1 | Yes | Yes |
| T2 | Yes | Yes |
| T3 | Yes | Yes |

The home configuration has zero insertion distance because the needle is retracted. The target insertion limits describe the depths required to reach prostate targets rather than the full mechanical insertion range.

## 5. Predicted Post-Motion Marker Positions

The registration markers are rigidly attached to the robot assembly.

Their positions change as the shaft undergoes longitudinal translation and axial rotation. Needle insertion does not change the positions of M1, M2, and M3.

The axial rotation matrix is:

$$
R_z(\theta)=\left[\begin{array}{ccc}
\cos\theta & -\sin\theta & 0 \\
\sin\theta & \cos\theta & 0 \\
0 & 0 & 1
\end{array}\right]
$$

The homogeneous shaft transformation is:

$$
H(t,\theta)=\left[\begin{array}{cccc}
\cos\theta & -\sin\theta & 0 & 0 \\
\sin\theta & \cos\theta & 0 & 0 \\
0 & 0 & 1 & t \\
0 & 0 & 0 & 1
\end{array}\right]
$$

The predicted marker position in the fixed MRI frame is:

$$
M_i^{\mathrm{predicted}}=R_z(\theta)M_i^{\mathrm{reference}}+\left[\begin{array}{c}
0 \\
0 \\
t
\end{array}\right]
$$

Since the reference markers have zero X-coordinates, their transformed coordinates simplify to:

$$
x_i'=-y_i\sin\theta
$$

$$
y_i'=y_i\cos\theta
$$

$$
z_i'=z_i+t
$$

Consequently:

$$
M_1'=(60\sin\theta,-60\cos\theta,-100+t)
$$

$$
M_2'=(0,0,-100+t)
$$

$$
M_3'=(10\sin\theta,-10\cos\theta,-20+t)
$$

### 5.1 Home Configuration

| Marker | X (mm) | Y (mm) | Z (mm) |
|---|---:|---:|---:|
| M1 | 0.000000 | -60.000000 | -100.000000 |
| M2 | 0.000000 | 0.000000 | -100.000000 |
| M3 | 0.000000 | -10.000000 | -20.000000 |

### 5.2 Target T1

| Marker | X (mm) | Y (mm) | Z (mm) |
|---|---:|---:|---:|
| M1 | -11.766968 | -58.834841 | -95.990195 |
| M2 | 0.000000 | 0.000000 | -95.990195 |
| M3 | -1.961161 | -9.805807 | -15.990195 |

### 5.3 Target T2

| Marker | X (mm) | Y (mm) | Z (mm) |
|---|---:|---:|---:|
| M1 | 9.863939 | -59.183635 | -105.827625 |
| M2 | 0.000000 | 0.000000 | -105.827625 |
| M3 | 1.643990 | -9.863939 | -25.827625 |

### 5.4 Target T3

| Marker | X (mm) | Y (mm) | Z (mm) |
|---|---:|---:|---:|
| M1 | 10.733126 | -59.032195 | -115.901699 |
| M2 | 0.000000 | 0.000000 | -115.901699 |
| M3 | 1.788854 | -9.838699 | -35.901699 |

M2 remains on the shaft rotation axis for all configurations. Its X and Y coordinates remain unchanged, while its Z-coordinate changes according to the longitudinal translation.

M1 experiences the greatest transverse displacement because it has the largest radial distance from the rotation axis.

## 6. Marker Geometry Preservation

Since the shaft transformation is rigid, the pairwise distances between registration markers must remain constant.

The reference marker distances are:

$$
D_{12}=\|M_1-M_2\|_2=60.000000\ \mathrm{mm}
$$

$$
D_{13}=\sqrt{50^2+80^2}=94.339811\ \mathrm{mm}
$$

$$
D_{23}=\sqrt{10^2+80^2}=80.622577\ \mathrm{mm}
$$

The numerical results are:

| Configuration | M1-M2 (mm) | M1-M3 (mm) | M2-M3 (mm) |
|---|---:|---:|---:|
| Home | 60.000000 | 94.339811 | 80.622577 |
| T1 | 60.000000 | 94.339811 | 80.622577 |
| T2 | 60.000000 | 94.339811 | 80.622577 |
| T3 | 60.000000 | 94.339811 | 80.622577 |

The maximum observed marker geometry error is:

$$
e_{\mathrm{geometry,max}}=7.105427\times10^{-15}\ \mathrm{mm}
$$

This confirms that the rigid marker geometry is preserved within floating-point numerical precision.

## 7. MRI-to-Current-Robot Registration

The fixed MRI frame and robot home frame remain coincident throughout the idealized experiment.

However, the current robot frame moves with the shaft.

The shaft pose maps points from the current robot frame into the fixed home frame.

The MRI-to-current-robot transformation therefore corresponds to the inverse shaft pose:

$$
H_{\mathrm{MRI}\rightarrow\mathrm{current}}=H(t,\theta)^{-1}
$$

Expanding the inverse transformation gives:

$$
H(t,\theta)^{-1}=\left[\begin{array}{cccc}
\cos\theta & \sin\theta & 0 & 0 \\
-\sin\theta & \cos\theta & 0 & 0 \\
0 & 0 & 1 & -t \\
0 & 0 & 0 & 1
\end{array}\right]
$$

The Q1 registration algorithm is applied to the predicted MRI marker positions to recover this transformation independently.

### 7.1 Registration Validation

The maximum absolute element-wise difference between the recovered transformation and the expected inverse shaft pose is calculated.

| Configuration | Registration matrix error |
|---|---:|
| Home | 1.421085e-14 |
| T1 | 1.776357e-14 |
| T2 | 4.263256e-14 |
| T3 | 1.421085e-14 |

All registration matrix errors are below the numerical tolerance of 1e-9.

This verifies consistency between the shaft transformation and the Q1 registration implementation.

The matrix-element error is a numerical consistency metric rather than a physical targeting error measured in millimetres.

## 8. Forward Kinematics and Needle Alignment

The forward kinematics established in Q3 are reused to calculate the predicted needle tip.

$$
x=\frac{d}{\sqrt{2}}\sin\theta
$$

$$
y=-\frac{d}{\sqrt{2}}\cos\theta
$$

$$
z=t+\frac{d}{\sqrt{2}}
$$

The ideal targeting error is calculated as:

$$
TRE=\|P_{\mathrm{tip}}-T\|_2
$$

### 8.1 Predicted Needle Tip Positions

| Target | Desired position (mm) | Predicted tip (mm) | Targeting error (mm) |
|---|---|---|---:|
| T1 | (-10, -50, 55) | (-10, -50, 55) | 1.020439e-14 |
| T2 | (10, -60, 55) | (10, -60, 55) | 1.776357e-15 |
| T3 | (10, -55, 40) | (10, -55, 40) | 1.776357e-15 |

All three prescribed targets are reached within numerical precision.

### 8.2 Local Robot Frame Alignment

In the current robot frame, the expected needle tip is:

$$
P_{\mathrm{local}}=\left(0,-\frac{d}{\sqrt{2}},\frac{d}{\sqrt{2}}\right)
$$

The desired MRI target is transformed into the current robot frame using the recovered registration.

$$
T_{\mathrm{local}}=H_{\mathrm{MRI}\rightarrow\mathrm{current}}T_{\mathrm{MRI}}
$$

The transformation above is applied using homogeneous coordinates.

The resulting local alignment error is:

$$
e_{\mathrm{local}}=\|T_{\mathrm{local}}-P_{\mathrm{local}}\|_2
$$

| Target | Local alignment error (mm) |
|---|---:|
| T1 | 1.215546e-14 |
| T2 | 5.727151e-14 |
| T3 | 3.190450e-14 |

These results confirm consistency between the recovered MRI registration and the planned needle trajectory.

## 9. Three-Dimensional Visualizations

The software generates four individual robot configurations and one combined visualization.

Each visualization contains:

- An idealized spherical prostate phantom.
- A cylindrical robot shaft.
- The shaft rotation axis and needle guide origin.
- Registration markers M1, M2, and M3.
- The three prescribed lesion targets.
- The active target for each inserted configuration.
- The internal needle path and externally inserted needle segment.
- The predicted needle tip.
- The corresponding joint settings.

The visualizations use consistent coordinate limits, spatial scaling, and viewing angles.

The needle insertion distance is measured from the guide origin on the shaft axis.

For a shaft radius of 15 mm and needle angle of 45 degrees, the distance from the guide origin to the shaft surface is:

$$
d_{\mathrm{exit}}=\frac{15}{\sin45^\circ}=21.213203\ \mathrm{mm}
$$

The internal needle path is displayed using a dashed red line, while the needle segment extending beyond the shaft is displayed using a solid red line.

### 9.1 Home Configuration

![Home Configuration](results/home_configuration.png)

The robot is in its initial configuration with zero translation, rotation, and insertion. All three lesion targets and reference registration markers are displayed.

The needle is retracted.

### 9.2 Target T1 Configuration

![Target T1 Configuration](results/t1_configuration.png)

The shaft undergoes positive longitudinal translation and negative axial rotation.

The inserted needle tip aligns with T1.

### 9.3 Target T2 Configuration

![Target T2 Configuration](results/t2_configuration.png)

The shaft undergoes negative longitudinal translation and positive axial rotation.

The inserted needle tip aligns with T2.

### 9.4 Target T3 Configuration

![Target T3 Configuration](results/t3_configuration.png)

The shaft undergoes a greater negative longitudinal translation than the T2 configuration.

The inserted needle tip aligns with T3.

### 9.5 Combined Targeting Configurations

![Combined Targeting Configurations](results/targeting_configurations.png)

Visual inspection confirms that the home configuration has a retracted needle and that each inserted needle tip overlaps its corresponding lesion target.

The numerical forward kinematics results independently confirm the observed alignment.

The visualizations represent the idealized mathematical geometry rather than actual MRI acquisitions or exact commercial phantom anatomy.

## 10. Proposed Experimental MRI Verification Workflow

The following workflow describes how the calculated targeting configurations could be verified experimentally using the Sun Nuclear Model 053L prostate phantom.

### 10.1 Initial MRI Acquisition and Registration

Position the robot and prostate phantom in the MRI scanner with the robot in its home configuration and the needle retracted.

Establish the coincident MRI and robot home frames specified for the experiment.

Acquire an initial MRI dataset and identify the three prescribed lesion targets.

Localize registration markers M1, M2, and M3 using the marker localization methodology developed in Q6.

Apply the Q1 registration algorithm to calculate the initial MRI-to-robot transformation.

Under ideal coincident-frame conditions, the recovered transformation should be approximately the identity matrix.

Any significant discrepancy should be investigated before proceeding.

### 10.2 Target Planning

Select one of the three lesion targets.

Calculate the corresponding longitudinal translation, axial rotation, and needle insertion distance using the inverse kinematics established in Q3.

Verify that the target lies inside the prostate workspace and that the calculated joint settings satisfy the Q2 workspace limits.

The needle angle and deflection calibration established in Q5 should also be considered when preparing a physical experiment.

### 10.3 Shaft Motion and Marker Verification

Translate and rotate the shaft according to the calculated target-specific joint settings while keeping the needle retracted.

Acquire updated MRI measurements of M1, M2, and M3.

Compare the measured marker positions with the predicted post-motion marker positions calculated in Section 5.

The individual marker discrepancy is:

$$
e_i=\|M_i^{\mathrm{measured}}-M_i^{\mathrm{predicted}}\|_2
$$

The RMS marker discrepancy is:

$$
e_{\mathrm{RMS}}=\sqrt{\frac{e_1^2+e_2^2+e_3^2}{3}}
$$

Verify that the measured pairwise marker distances remain consistent with the reference rigid marker geometry within experimental measurement uncertainty.

Apply the Q1 registration algorithm to the updated MRI marker measurements to recover the MRI-to-current-robot transformation.

Compare the recovered transformation with the expected inverse shaft pose.

Transform the desired lesion target into the current robot frame and verify its alignment with the planned needle trajectory.

If significant discrepancies are observed, investigate marker localization, registration, and shaft positioning before proceeding with needle insertion.

The numerical tolerance used for software testing is not an experimental MRI acceptance threshold.

### 10.4 Needle Insertion

After satisfactory experimental marker and alignment verification, advance the needle according to the planned insertion distance.

For the ideal model, the calculated insertion distance places the needle tip at the prescribed target.

In a physical experiment, needle angle deviations, deflection, mechanical positioning errors, and phantom deformation may affect the achieved position.

### 10.5 Post-Insertion MRI Verification

Acquire cross-sectional MRI images after needle insertion.

Inspect axial, sagittal, and coronal images through the lesion target and needle tip.

Identify the actual needle tip position and lesion centre in the MRI coordinate frame.

Calculate the measured targeting error:

$$
TRE_{\mathrm{measured}}=\|P_{\mathrm{tip}}^{\mathrm{MRI}}-T^{\mathrm{MRI}}\|_2
$$

Expanding the Euclidean distance:

$$
TRE_{\mathrm{measured}}=\sqrt{(x_p-x_t)^2+(y_p-y_t)^2+(z_p-z_t)^2}
$$

The maximum allowable targeting error established in Q4 is:

$$
TRE_{\mathrm{max}}=3.0\ \mathrm{mm}
$$

The measured targeting error can therefore be evaluated against the geometric coverage criterion:

$$
TRE_{\mathrm{measured}}\leq3.0\ \mathrm{mm}
$$

This criterion assumes a spherical ablation zone with a diameter of 12 mm and a spherical lesion with a diameter of 6 mm.

It does not constitute a complete clinical safety or treatment acceptance criterion.

### 10.6 Repetition for All Targets

Following the verification of each target, retract the needle and return the robot to its home configuration.

Repeat the targeting workflow independently for T1, T2, and T3.

Record the measured marker positions, recovered registration, joint settings, actual needle tip position, and measured targeting error for each experimental configuration.

The experimental procedure described above is proposed rather than physically performed as part of the numerical implementation.

## 11. Relationship to Previous Assignment Tasks

| Task | Contribution to the targeting workflow |
|---|---|
| Q1 - MRI-to-Robot Transform | Initial and post-motion rigid registration |
| Q2 - Workspace | Target reachability and joint limit verification |
| Q3 - Inverse Kinematics | Target-specific joint settings and forward kinematics |
| Q4 - Maximum Targeting Error | Geometric targeting error acceptance criterion |
| Q5 - Calibration: Angle and Deflection | Needle calibration considerations for physical experiments |
| Q6 - MRI Marker Localization | Localization of registration markers from MRI measurements |
| Q7 - Targeting Error Simulation | Statistical characterization of marker localization uncertainty |
| Q8 - Targeting Workflow | Integration into a complete targeting and verification workflow |

The numerical Q8 implementation directly reuses the Q1, Q2, and Q3 software modules.

The results of Q4, Q5, Q6, and Q7 inform the proposed experimental verification methodology.

Q7 established an allowable per-coordinate Gaussian marker localization standard deviation of approximately 0.450 mm for the two evaluated workspace locations under the selected 95% success criterion.

This corresponds to an RMS Euclidean marker localization error of approximately 0.779 mm.

These statistical results characterize the specific Q7 simulation conditions and do not guarantee equivalent targeting accuracy throughout the entire workspace or during a physical experiment.

## 12. Software Implementation

The implementation uses Python, NumPy, and Matplotlib.

No additional external dependencies are required beyond the existing repository requirements.

### 12.1 Directory Structure

    targeting_workflow/
        __init__.py
        targeting_workflow.py
        examples.py
        test_targeting_workflow.py
        README.md
        results/
            home_configuration.png
            t1_configuration.png
            t2_configuration.png
            t3_configuration.png
            targeting_configurations.png
            validation.txt

### 12.2 Main Functions

| Function | Description |
|---|---|
| `validate_target()` | Validates target coordinates and workspace membership |
| `predict_marker_positions()` | Predicts post-motion MRI marker coordinates |
| `marker_distances()` | Calculates pairwise marker distances |
| `marker_geometry_error()` | Evaluates preservation of rigid marker geometry |
| `recover_registration()` | Recovers the MRI-to-current-robot transformation |
| `registration_error()` | Compares recovered and expected transformations |
| `needle_trajectory()` | Generates points along the ideal needle trajectory |
| `home_configuration()` | Constructs the initial robot configuration |
| `calculate_target_configuration()` | Calculates a target-specific configuration |
| `calculate_all_configurations()` | Generates the home and three target configurations |
| `validate_configuration()` | Validates an individual configuration |
| `validate_workflow()` | Validates the complete targeting workflow |

The `examples.py` module generates numerical validation results and all five three-dimensional visualizations.

## 13. Running Unit Tests

From the repository root, execute:

```bash
python -m unittest targeting_workflow.test_targeting_workflow -v
```

The Q8 module contains 20 unit tests.

| Test category | Number of tests |
|---|---:|
| Experimental geometry | 4 |
| Target validation | 3 |
| Inverse kinematics | 3 |
| Marker prediction | 4 |
| Registration | 3 |
| Needle trajectory | 2 |
| Complete workflow integration | 1 |
| Total | 20 |

The observed Q8 unit test results were:

```text
Ran 20 tests in 0.167s

OK
```

All 20 Q8 unit tests passed successfully.

## 14. Running the Validation Example

From the repository root, execute:

```bash
python -m targeting_workflow.examples
```

The validation example calculates:

- Experimental geometry.
- Target-specific joint configurations.
- Predicted MRI marker positions.
- Pairwise marker distances.
- Recovered registration transformations.
- Forward kinematics and targeting errors.
- Local target alignment errors.
- Complete workflow validation results.

The example also generates all five visualization files in the `results` directory.

The complete saved numerical and testing results are available in:

[Validation Results](results/validation.txt)

## 15. Numerical Validation Results

A numerical tolerance of 1e-9 is used to verify mathematical consistency.

| Validation criterion | Home | T1 | T2 | T3 |
|---|---|---|---|---|
| Marker geometry preserved | PASS | PASS | PASS | PASS |
| Registration recovered | PASS | PASS | PASS | PASS |
| Trajectory endpoint correct | PASS | PASS | PASS | PASS |
| Home transform identity | PASS | N/A | N/A | N/A |
| Needle retracted | PASS | N/A | N/A | N/A |
| Inside workspace | N/A | PASS | PASS | PASS |
| Within joint limits | N/A | PASS | PASS | PASS |
| Target reached | N/A | PASS | PASS | PASS |
| Local target alignment | N/A | PASS | PASS | PASS |

All 26 individual configuration validation checks passed.

The overall workflow validation results were:

```text
Configurations validated: 4 / 4
Overall workflow validation: PASS
```

The maximum observed ideal targeting error across the three lesion targets was:

$$
TRE_{\mathrm{observed,max}}=1.020439\times10^{-14}\ \mathrm{mm}
$$

The maximum observed local alignment error was:

$$
e_{\mathrm{local,max}}=5.727151\times10^{-14}\ \mathrm{mm}
$$

These negligible errors are attributable to floating-point numerical precision.

## 16. Full Repository Integration Testing

To verify that the Q8 implementation does not introduce regressions in the previously implemented assignment modules, execute:

```bash
python -m unittest discover -v
```

The saved full repository integration test results were:

```text
Ran 77 tests in 4.405s

OK
```

All 77 repository tests passed successfully.

## 17. Limitations

The following limitations apply to the numerical targeting workflow:

- The prostate phantom is represented using the simplified spherical geometry established in Q2 rather than exact Sun Nuclear Model 053L anatomy.
- The robot shaft is represented using an illustrative cylindrical geometry with local Z-coordinate endpoints of -110 mm and +30 mm.
- Registration markers are represented by their centre coordinates.
- The lesion targets are represented as points rather than volumetric anatomical structures.
- The needle follows an ideal straight trajectory at 45 degrees.
- Needle deflection and calibrated needle angle deviations are not directly incorporated into the ideal Q8 configurations.
- Predicted MRI marker positions are exact numerical coordinates rather than experimentally localized measurements.
- MRI distortion, measurement noise, mechanical positioning uncertainty, and phantom deformation are not simulated in Q8.
- Workspace membership and joint limit compliance do not constitute collision detection or verification of anatomical trajectory safety.
- Numerical validation does not establish physical targeting accuracy.
- The proposed MRI verification workflow has not been physically performed.
- The Q4 targeting error threshold is a simplified geometric coverage criterion rather than a complete clinical treatment acceptance criterion.

## 18. Conclusion

A complete idealized MRI-guided robotic targeting workflow was developed for three prescribed prostate lesion targets.

Target-specific inverse kinematics were calculated, and all three configurations satisfied the workspace and joint limits established in Q2.

The post-motion registration marker positions were predicted using rigid shaft transformations, and the reference marker geometry was preserved across all configurations.

The recovered MRI-to-current-robot transformations were consistent with the expected inverse shaft poses.

Forward kinematics confirmed that all three prescribed targets were reached within floating-point numerical precision.

Three-dimensional visualizations were generated for the home configuration and all three inserted-needle configurations. Visual inspection confirmed alignment between the predicted needle tips and their corresponding lesion targets.

A proposed experimental MRI verification workflow was developed to describe initial registration, post-motion marker verification, needle insertion, and post-insertion targeting accuracy assessment.

All four numerical configurations, all 20 Q8 unit tests, and all 77 repository integration tests passed successfully.
