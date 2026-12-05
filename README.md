# CISC330_MRI-prostate-fla_F26
MRI-guided robotic focal laser ablation of prostate cancer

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

