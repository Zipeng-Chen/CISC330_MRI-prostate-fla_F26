# Q2 - Robot Workspace

## 1. Geometry and Assumptions

The prostate is modelled as a sphere with a radius of 30 mm.
The rectal wall thickness is 10 mm, and the robot shaft has
a diameter of 30 mm (radius of 15 mm).

The needle is inserted at a fixed angle of 45 degrees relative
to the longitudinal axis of the robot shaft.

Following the coordinate system defined in the main README
and the inverse kinematics module:

- The origin is the robot centre (Ctr).
- The z-axis represents the longitudinal shaft axis.
- The positive y-axis points upwards.
- The needle points towards negative y in the home position.
- Needle insertion is measured from Ctr.

The radial distance from the shaft centre to the prostate
centre is:

$$
D = 15 + 10 + 30 = 55 \text{ mm}
$$

Consistent with the inverse kinematics validation examples,
the prostate centre is assumed to be:

$$
C = (0,-55,50) \text{ mm}
$$

Therefore, the prostate workspace is defined by:

$$
x^2+(y+55)^2+(z-50)^2 \leq 30^2
$$

The analysis assumes ideal rigid-body kinematics, a straight
needle, and no mechanical or anatomical collision constraints.

## 2. Workspace Equations

Let:

- $t$ be the longitudinal translation (mm).
- $\theta$ be the axial rotation (degrees).
- $d$ be the needle insertion distance (mm).
- $\rho$ be the radial distance from the shaft axis (mm).

The radial distance of a target is:

$$
\rho = \sqrt{x^2+y^2}
$$

Using the inverse kinematics equations:

$$
t = z-\rho
$$

$$
\theta = \mathrm{atan2}(x,-y)
$$

$$
d = \sqrt{2}\rho
$$

These equations are used to determine the minimum and maximum
joint settings required to reach every point within the prostate.

## 3. Longitudinal Translation Range

At the prostate centre, the required translation is:

$$
t_C = 50-55=-5 \text{ mm}
$$

The maximum combined variation in longitudinal position and
radial distance occurs along a 45-degree direction in the
radial-longitudinal plane.

For a sphere of radius $R=30$ mm, this variation is:

$$
\Delta t = \sqrt{2}R
$$

$$
\Delta t = 30\sqrt{2}=42.426 \text{ mm}
$$

Therefore:

$$
t_{\min}=-5-30\sqrt{2}=-47.426 \text{ mm}
$$

$$
t_{\max}=-5+30\sqrt{2}=37.426 \text{ mm}
$$

The required longitudinal translation range is:

$$
-47.426 \leq t \leq 37.426 \text{ mm}
$$

The total required translation stroke is:

$$
37.426-(-47.426)=84.853 \text{ mm}
$$

## 4. Axial Rotation Range

The maximum axial rotation occurs when the radial direction
from the shaft axis is tangent to the circular projection
of the prostate onto the xy-plane.

Using the prostate radius and the distance from the shaft
axis to the prostate centre:

$$
\sin(\theta_{\max})=\frac{30}{55}
$$

$$
\theta_{\max}=\sin^{-1}\left(\frac{30}{55}\right)
$$

$$
\theta_{\max}=33.056^\circ
$$

Due to the symmetry of the prostate about the yz-plane,
the required axial rotation range is:

$$
-33.056^\circ \leq \theta \leq 33.056^\circ
$$

The total required angular range is approximately:

$$
66.111^\circ
$$

## 5. Needle Insertion Range

The minimum and maximum radial distances from the shaft
axis to the prostate are:

$$
\rho_{\min}=55-30=25 \text{ mm}
$$

$$
\rho_{\max}=55+30=85 \text{ mm}
$$

Since the needle is inserted at 45 degrees:

$$
d=\frac{\rho}{\sin(45^\circ)}
$$

Therefore:

$$
d_{\min}=25\sqrt{2}=35.355 \text{ mm}
$$

$$
d_{\max}=85\sqrt{2}=120.208 \text{ mm}
$$

The required needle insertion range for targeting points
within the prostate is:

$$
35.355 \leq d \leq 120.208 \text{ mm}
$$

The difference between the maximum and minimum insertion
depths is:

$$
\Delta d=120.208-35.355=84.853 \text{ mm}
$$

However, since the needle starts at zero insertion in the
home position, the mechanism must support an insertion
distance of at least 120.208 mm.

## 6. Summary of Required Joint Ranges

| Joint | Minimum | Maximum | Total Range |
| --- | ---: | ---: | ---: |
| Longitudinal translation | -47.426 mm | 37.426 mm | 84.853 mm |
| Axial rotation | -33.056° | 33.056° | 66.111° |
| Needle insertion | 35.355 mm | 120.208 mm | 84.853 mm |

## 7. Workspace Coverage

The forward kinematics equations for the needle tip are:

$$
x=\frac{d}{\sqrt{2}}\sin(\theta)
$$

$$
y=-\frac{d}{\sqrt{2}}\cos(\theta)
$$

$$
z=t+\frac{d}{\sqrt{2}}
$$

For every target satisfying:

$$
x^2+(y+55)^2+(z-50)^2 \leq 900
$$

the corresponding inverse kinematics solution lies within
the calculated joint ranges.

Therefore, under the stated ideal kinematic assumptions,
the robot can reach every point within the spherical
prostate workspace.

These joint ranges describe the limits required for complete
prostate coverage. Not every combination of joint settings
within these ranges necessarily places the needle tip inside
the prostate.


## 8. Software Implementation and Validation

The workspace module calculates the analytical joint limits
and reuses the existing forward and inverse kinematics
implementations developed in Part A.

Numerical validation uses 10,000 uniformly distributed
targets inside the spherical prostate with a fixed random
seed of 42 to ensure reproducibility.

The validation checks whether each target can be reached
within the calculated joint limits and whether forward
kinematics reconstructs the original target.

Unit tests also verify the exact boundary points associated
with the minimum and maximum joint settings.

### 8.1 Running the Unit Tests

From the repository root, run:

```bash
python -m unittest workspace.test_workspace -v
```

### 8.2 Running the Validation Example

```bash
python -m workspace.examples
```

### 8.3 Validation Results

All eight unit tests passed successfully.

| Validation Metric | Result |
| --- | ---: |
| Unit tests passed | 8/8 |
| Total sampled targets | 10,000 |
| Reachable targets | 10,000 |
| Sampled workspace coverage | 100% |
| Maximum reconstruction error | 2.131628e-14 mm |
| Mean reconstruction error | 3.869125e-15 mm |
| Overall validation | PASS |

The numerical results agree with the analytical joint
limits. All 10,000 sampled targets were reachable within
the calculated joint ranges.

The negligible reconstruction errors are consistent with
floating-point rounding. These results support the
analytical workspace derivation under the stated ideal
kinematic assumptions.

The validation does not account for mechanical collisions,
anatomical constraints, or needle deflection.

Recorded numerical results are available in
[results/validation.txt](results/validation.txt).