# MRI-guided robotic focal laser ablation of prostate cancer

CISC/CMPE 330 · Assignment 3 · Fall 2026

This project simulates how a robot uses MRI marker measurements to aim a needle at three targets in a prostate phantom. Part A supplies the registration, kinematics, and calibration methods. Part B uses them to study reachability, targeting error, and the final phantom configurations.

## Assignment results

| Question | Part | Points | Result |
|---|:---:|---:|---|
| Q1 · [MRI-to-robot transform](mri_to_robot_transform/README.md) | A | 13 | Recovered three known rigid transforms. The largest marker residual was below $3\times10^{-14}$ mm. |
| Q2 · [Workspace](workspace/README.md) | B | 5 | The 30 mm radius prostate requires shaft translation from −47.43 to +37.43 mm, rotation of ±33.06°, and target insertion depths of 35.36–120.21 mm. All 10,000 sampled targets were reachable. |
| Q3 · [Forward kinematics](forward_kinematics/README.md) and [inverse kinematics](inverse_kinematics/README.md) | A | 18 | The translation, rotation, and combined-motion cases returned the three hand-calculated tips within floating-point precision. |
| Q4 · [Maximum targeting error](maximum_targeting_error/README.md) | B | 6 | A 12 mm diameter ablation sphere fully covers a 6 mm diameter lesion when their centres are at most **3 mm** apart. |
| Q5 · [Needle calibration](needle_calibration/README.md) | A | 19 | From 123 simulated observations, the estimator recovered a 45° guide angle and 2.50 mm lateral deflection at 50 mm insertion. [Deflection plot](needle_calibration/results/calibration.png) |
| Q6 · [MRI marker localization](marker_localization/README.md) | B | 19 | Across four supplied datasets, the 3D root-mean-square (RMS) marker localization error ranged from 1.697 to 2.783 mm. |
| Q7 · [Targeting error simulation](targeting_error_simulation/README.md) | B | 10 | The largest tested per-coordinate noise standard deviation that met the 3 mm criterion at both evaluated targets was **0.45 mm**. [Tolerance results](targeting_error_simulation/results/mle_tolerance.csv) |
| Q8 · [Phantom targeting workflow](targeting_workflow/README.md) | B | 10 | The simulated tip reached T1, T2, and T3 within floating-point precision. [Home and three target configurations](targeting_workflow/results/targeting_configurations.png) |

**How Q6 and Q7 relate.** Q7 used independent Gaussian marker errors and required the 95th percentile of target registration error to stay at or below 3 mm. Its 0.45 mm per-coordinate tolerance corresponds to **0.779 mm 3D RMS marker error**. All four Q6 datasets exceeded that benchmark. Some markers shared a projection peak, so their errors may be correlated. Determining whether any measured case exceeded 3 mm at a target requires applying the registration from those measured markers to a known target. Q8 demonstrates alignment under ideal geometry.

## Run the project

From the repository root in PowerShell, create the environment once and install the dependencies:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the full suite (77 tests at the merged revision):

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```

To regenerate the calibration plot or the four-panel phantom figure, run the corresponding example:

```powershell
.\.venv\Scripts\python.exe -m needle_calibration.demo
.\.venv\Scripts\python.exe -m targeting_workflow.examples
```

Each task README links to its implementation and gives its validation procedure. Open the [Q8 numerical results](targeting_workflow/results/validation.txt) to compare each prescribed target with its reconstructed tip in all three dimensions.

## Shared robot frame

![Robot home position with marker coordinates, positive joint motions, and the MRI-to-robot transform](docs/home-position.svg)

Both parts use a right-handed robot frame. The origin $O=(0,0,0)$ is the point marked **Ctr** in the assignment, where the shaft centreline intersects the nominal needle line. In the side view, $+z$ points right along the shaft, $+y$ points up, and $+x$ points into the page.

### Home position and positive joint motions

At home, translation $t=0$ mm, shaft rotation $\theta=0^\circ$, and needle insertion $d=0$ mm.

| Joint | Positive motion |
|---|---|
| Translation $t$ | The end effector moves along $+z$. |
| Shaft rotation $\theta$ | The shaft rotates about $+z$ by the right-hand rule. Looking from $+z$ toward the origin, positive rotation is counterclockwise, from $+x$ toward $+y$. |
| Needle insertion $d$ | The needle advances along its guide. At zero shaft rotation, the guide lies in the $yz$ plane and points $45^\circ$ from $+z$ toward $-y$. |

### Marker coordinates

Use the order **M1, M2, M3** for localization and registration. These coordinates are fixed in the moving robot frame.

| Marker | $x$ (mm) | $y$ (mm) | $z$ (mm) |
|---|---:|---:|---:|
| M1 | 0 | −60 | −100 |
| M2 | 0 | 0 | −100 |
| M3 | 0 | −10 | −20 |

### MRI-to-robot transform

The $4\times4$ transform $F_{\mathrm{robot}\leftarrow\mathrm{MRI}}$ takes a point **from MRI coordinates into robot coordinates**. Both parts use homogeneous column vectors with entries $(x,y,z,1)$.

$$
\mathbf{p}_{\mathrm{robot}} =
F_{\mathrm{robot}\leftarrow\mathrm{MRI}}\,\mathbf{p}_{\mathrm{MRI}}.
$$

In the **ideal aligned home case**, the MRI and robot frames coincide. The transform is the identity $I_4$, and the MRI marker coordinates match the table above.
After shaft motion, registration maps MRI points into the **current moving robot frame**. The forward and inverse kinematics express needle-tip positions in the **fixed home frame**.

## References

- *MRI-guided Robotic Focal Laser Ablation of Prostate Cancer*,
  CISC/CMPE 330 Assignment 3 (2026): robot geometry, registration marker
  coordinates, workspace requirements, forward and inverse kinematics,
  needle calibration, MRI marker localization, targeting error simulation,
  experimental targeting workflow, and the grading rubric.

- Gabor Fichtinger, *Calibration* (2026): mathematical principles of
  surgical tool calibration, least-squares estimation, and geometric
  calibration of interventional instruments.

- *MathPrimer-Part3*: homogeneous coordinate transformations, rotation
  matrices, rigid-body registration, and the distinction between marker
  localization error and target registration error.

- Wolfram MathWorld, *Kabsch Algorithm*: rigid-body registration using
  corresponding 3D marker positions, rotation estimation, and
  least-squares alignment.
  https://mathworld.wolfram.com/KabschAlgorithm.html

- NumPy Documentation, *numpy.linalg.svd*: singular value decomposition
  for rigid-body registration and rotation estimation.
  https://numpy.org/doc/stable/reference/generated/numpy.linalg.svd.html

- NumPy Documentation, *numpy.random.Generator.normal*: Gaussian noise
  generation for Monte Carlo simulation of MRI marker localization
  uncertainty.
  https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.normal.html

- NumPy Documentation, *numpy.percentile*: empirical percentile
  calculation for evaluating targeting error distributions and
  determining acceptable marker localization uncertainty.
  https://numpy.org/doc/stable/reference/generated/numpy.percentile.html

- Matplotlib Documentation, *The mplot3d Toolkit*: three-dimensional
  visualization of the prostate workspace, registration markers,
  robot configurations, lesion targets, and needle trajectories.
  https://matplotlib.org/stable/api/toolkits/mplot3d.html

