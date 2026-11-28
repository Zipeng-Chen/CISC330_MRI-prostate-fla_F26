# Inverse kinematics

Kinematic targets and outputs use the **fixed home frame** $H$. The joint variables are shaft translation $t$ in mm, right-handed shaft rotation $\theta$ about $+z$, and insertion $d\ge0$ in mm along the ideal guide. Public functions take angles in degrees. At zero insertion the ideal tip is at the model origin of the moving frame. We use the encoder's along-guide travel for $d$. In the handout's diagram, the two equal components in $(0,-\mathrm{depth},\mathrm{depth})$ each equal $d/\sqrt{2}$ at $45^\circ$.

**Inverse.** Measure the target's radius from the shaft axis as $r=\sqrt{x^2+y^2}$. The length of the transverse projection is $d\sin\alpha=r$. The azimuth starts at $-y$ and turns toward $+x$. Thus

$$
d=r/\sin\alpha,\qquad \theta=\operatorname{atan2}(x,-y),\qquad
t=z-d\cos\alpha=z-r \quad(\alpha=45^\circ).
$$

On the shaft axis, $d=0$ and any shaft angle produces the same tip. The implementation returns $\theta=0$ and $t=z$. This geometric inverse assumes unrestricted shaft translation and rotation. Member B can apply the workspace limits to the returned joint settings.

**Hand predictions and test results.** To make a pure shaft rotation observable, hold insertion fixed at $50\sqrt2$ mm in all three cases. With the shaft stages at zero this sets the reference tip to $(0,-50,50)$. The labels below describe which **shaft stages** move from that reference. For the test fixture, place the ideal 30 mm radius gland centre at $(0,-55,50)$ mm, directly below the shaft at the selected axial station (15 mm shaft radius + 10 mm wall + 30 mm gland radius). The three targets lie within 17 mm of this centre.

| Shaft motion | Target in $H$ (mm) | Hand prediction $(t,\theta,d)$ | Recovered tip (mm) | Round-trip error (mm) |
|---|---|---|---|---:|
| Translation | $(0,-50,55)$ | $(5,0^\circ,50\sqrt2)$ | $(0,-50,55)$ | 0 |
| Rotation | $(14,-48,50)$ | $(0,+16.260205^\circ,50\sqrt2)$ | $(14,-48,50)$ | $1.78\times10^{-15}$ |
| Combined | $(-14,-48,45)$ | $(-5,-16.260205^\circ,50\sqrt2)$ | $(-14,-48,45)$ | $1.78\times10^{-15}$ |

For the rotation case, $14^2+48^2=50^2$, so $r=50$, $d=50\sqrt2$, and $t=50-50=0$. The shaft angle is $\tan^{-1}(14/48)$. Changing $x$ to $-14$ reverses the rotation, and reducing $z$ to 45 mm adds $-5$ mm of translation. These independent predictions check both directions and the composition of inverse followed by forward.

[Inverse solver](inverse.py) · [Numerical validation](results/validation.txt)


## Reproduce the checks

From the repository root with NumPy installed, run

```powershell
python -m unittest inverse_kinematics.test_inverse -v
```

[Task tests](test_inverse.py) · [Validation results](results/validation.txt)
