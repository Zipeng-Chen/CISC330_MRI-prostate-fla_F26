# Forward kinematics

Kinematic targets and outputs use the **fixed home frame** $H$. The joint variables are shaft translation $t$ in mm, right-handed shaft rotation $\theta$ about $+z$, and insertion $d\ge0$ in mm along the ideal guide. Public functions take angles in degrees. At zero insertion the ideal tip is at the model origin of the moving frame. We use the encoder's along-guide travel for $d$. In the handout's diagram, the two equal components in $(0,-\mathrm{depth},\mathrm{depth})$ each equal $d/\sqrt{2}$ at $45^\circ$.

**Forward.** At zero shaft rotation the unit needle direction is $(0,-\sin\alpha,\cos\alpha)$, with $\alpha=45^\circ$. Multiply by $d$, rotate about $+z$, and then add the shaft translation:

$$
(x,y,z)=(d\sin\alpha\sin\theta,\;-d\sin\alpha\cos\theta,\;t+d\cos\alpha).
$$

[Forward solver](forward.py) · [Ground-truth targets and round-trip tests](../inverse_kinematics/README.md)


## Reproduce the checks

From the repository root with NumPy installed, run

```powershell
python -m unittest forward_kinematics.test_forward -v
```

[Task tests](test_forward.py) · [Validation results](results/validation.txt)
