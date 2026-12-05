
# Q2: Workspace - Student and Chatbot transcript

[Q2 explanation and results](README.md) | [Q4 transcript](../maximum_targeting_error/transcript.md) | [Q6 transcript](../marker_localization/transcript.md) | [Q7 transcript](../targeting_error_simulation/transcript.md) | [Q8 transcript](../targeting_workflow/transcript.md)



## 1. Establishing the prostate workspace geometry

**Student:** How do we determine the prostate centre relative to the robot
home coordinate frame using the shaft radius, rectal wall thickness, and
prostate radius?

**Chatbot:** The prostate is represented as a sphere with a radius of 30 mm.
The robot shaft has a radius of 15 mm, and the rectal wall separating the
shaft surface from the prostate is 10 mm thick.

The radial distance between the shaft axis and the prostate centre is
therefore:

```text
D = shaft radius + rectal wall thickness + prostate radius
  = 15 + 10 + 30
  = 55 mm.
```

The prostate lies in the negative Y-direction according to the coordinate
system established for the robot.

Using the longitudinal centre coordinate of 50 mm established in the
project geometry, the prostate centre is:

```text
C = (0, -55, 50) mm.
```

The spherical workspace is consequently defined by:

```text
x^2 + (y+55)^2 + (z-50)^2 <= 30^2.
```

A target satisfying this inequality lies inside or on the boundary of the
idealized prostate.

The longitudinal coordinate of 50 mm is part of the adopted geometry.
It cannot be derived from the three radial dimensions alone.

This spherical representation simplifies the mathematical workspace
analysis. It does not reproduce the complete anatomical geometry of a
physical prostate phantom.

## 2. Deriving the required joint ranges

**Student:** How can we mathematically calculate the minimum and maximum
translation, rotation, and insertion distances required to reach every
point inside the prostate?

**Chatbot:** We can reuse the inverse kinematics established in Q3.

For a target T = (x,y,z), define its radial distance from the shaft axis:

```text
rho = sqrt(x^2 + y^2).
```

With the needle inclined at 45 degrees, the inverse kinematics become:

```text
Translation: t = z - rho
Rotation:    theta = atan2(x,-y)
Insertion:   d = sqrt(2)*rho.
```

The minimum and maximum radial distances are determined by the prostate
centre's radial distance and the prostate radius:

```text
rho_min = 55 - 30 = 25 mm
rho_max = 55 + 30 = 85 mm.
```

The required insertion distances are therefore:

```text
d_min = sqrt(2)*25 = 35.355 mm
d_max = sqrt(2)*85 = 120.208 mm.
```

For rotation, the extreme angles occur where a ray from the shaft axis
is tangent to the circular projection of the prostate onto the XY-plane.

The resulting right triangle gives:

```text
sin(theta_max) = 30/55

theta_max = asin(30/55)
          = approximately 33.056 degrees.
```

By symmetry, the minimum rotation is approximately -33.056 degrees.

Translation requires a different calculation because the radial and
longitudinal coordinates cannot independently reach their extreme values
at the same point on the sphere.

The translation function is:

```text
t = z - rho.
```

In the radial-longitudinal plane, its gradient is (-1,1), with magnitude
sqrt(2). The prostate centre corresponds to:

```text
t_center = 50 - 55 = -5 mm.
```

The translation extrema are consequently:

```text
t_min = -5 - 30*sqrt(2)
      = -47.426 mm

t_max = -5 + 30*sqrt(2)
      = 37.426 mm.
```

The complete analytical joint ranges are:

| Joint | Minimum | Maximum |
| --- | ---: | ---: |
| Translation (mm) | -47.426 | 37.426 |
| Rotation (degrees) | -33.056 | 33.056 |
| Insertion (mm) | 35.355 | 120.208 |

These ranges provide the individual joint extrema required to reach
the entire idealized spherical prostate.

## 3. Joint limits versus workspace membership

**Student:** If a robot configuration satisfies all three calculated joint
limits, does that automatically mean its needle tip is inside the prostate?
Also, why does the minimum insertion distance not equal zero?

**Chatbot:** These are two important distinctions.

The calculated joint limits describe the minimum and maximum values of
each joint required to reach the spherical prostate. They form a bounding
region in joint space.

However, not every combination of values within these independent ranges
corresponds to a point inside the prostate.

For example, consider:

```text
t = 37.426 mm
theta = 0 degrees
d = 120.208 mm.
```

Each joint individually satisfies its calculated limits.

Using forward kinematics:

```text
x = d/sqrt(2)*sin(theta)
y = -d/sqrt(2)*cos(theta)
z = t + d/sqrt(2).
```

The resulting needle tip is approximately:

```text
P = (0, -85, 122.426) mm.
```

Its distance from the prostate centre is:

```text
distance = sqrt((-85+55)^2 + (122.426-50)^2)
         = approximately 78.4 mm.
```

This exceeds the prostate radius of 30 mm, so the tip lies outside
the prostate despite satisfying the individual joint limits.

The implementation therefore distinguishes between:

- `within_joint_limits()`, which checks individual joint parameters.
- `is_inside_prostate()`, which checks Cartesian workspace membership.

The insertion range also describes the depths required to reach targets
inside the prostate, not the complete mechanical insertion range.

The home configuration has a retracted needle with d = 0 mm. The nearest
prostate target requires approximately 35.355 mm of insertion measured
from the needle guide origin.

The maximum required insertion from home is approximately 120.208 mm,
while the difference between the maximum and minimum target insertion
distances is approximately 84.853 mm.

These quantities should not be confused.

## 4. Numerical validation of workspace coverage

**Student:** How can we verify that our analytical joint limits actually
allow the robot to reach the entire prostate workspace?

**Chatbot:** We can perform numerical validation by generating a large
number of uniformly distributed target points inside the spherical
prostate.

A suitable method is to generate a random unit direction and a radial
distance using:

```text
r = R*U^(1/3),
```

where U is uniformly distributed between zero and one.

The cube root is necessary because the volume enclosed by a sphere
increases proportionally to the cube of its radius.

Sampling the radial distance directly from a uniform distribution would
produce too many points near the sphere centre relative to its volume.

For each sampled target:

1. Calculate its joint configuration using inverse kinematics.
2. Verify that the joint configuration satisfies the analytical limits.
3. Calculate the resulting needle tip using forward kinematics.
4. Compare the predicted tip with the original target.

The numerical targeting error is:

```text
error = norm(predicted_tip - original_target).
```

The implemented validation produced the following results using
10,000 sampled prostate targets:

| Validation metric | Result |
| --- | ---: |
| Sampled targets | 10,000 |
| Reachable targets | 10,000 |
| Observed workspace coverage | 100% |
| Maximum numerical error (mm) | 2.131628e-14 |
| Mean numerical error (mm) | 3.869125e-15 |

All eight workspace unit tests also passed.

The tests verify the analytical joint limits, translation extrema,
rotation extrema, insertion extrema, prostate centre reachability,
rejection of outside targets, rejection of invalid joint configurations,
and sampled workspace coverage.

The extremely small numerical errors are attributable to floating-point
precision rather than physical robot positioning accuracy.

The analytical derivation establishes the required joint extrema for
the continuous spherical workspace. The numerical sampling provides
additional evidence that the implemented inverse and forward kinematics
are consistent with those analytical results.

However, this validation does not establish collision-free motion,
physical targeting accuracy, or anatomical trajectory safety.

These calculations are implemented in [workspace.py](workspace.py).
The numerical validation is implemented in [examples.py](examples.py),
and the unit tests are available in [test_workspace.py](test_workspace.py).

The complete mathematical derivations and results are available in the
[Q2 README](README.md).
