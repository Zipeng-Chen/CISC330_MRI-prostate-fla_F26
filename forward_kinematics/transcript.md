# Q3. Forward kinematics

*Reconstructed project Q&A based on the implementation and its ground-truth cases.*

## Step 1 — What do the three joint settings measure?

**Student:** If I enter an insertion of 50 mm at zero shaft rotation, should the tip move 50 mm down and 50 mm forward?

**ChatGPT:** That would give a travel length of 50√2 mm. Our input d is distance **along** the needle. At 45°, a 50 mm insertion contributes about −35.36 mm along y and +35.36 mm along z. The other two inputs are shaft translation t in millimetres and right-handed shaft rotation θ about +z in degrees.

## Step 2 — Which motions are applied in which frame?

**Student:** The needle points toward −y and +z at zero angle. How do I find its tip after rotating and translating the shaft?

**ChatGPT:** Start in the moving frame with the tip at (0, −r, r), where r = d/√2. Rotate this point about +z, then add the shaft translation along z. In the fixed home frame the result is (r sin θ, −r cos θ, t + r).

**Student:** How can I check the rotation sign quickly?

**ChatGPT:** Imagine looking toward the origin from +z. A small positive shaft rotation turns the initial −y direction toward +x. A positive θ and positive insertion should give positive x.

## Step 3 — How do we make a pure shaft rotation visible?

**Student:** If the needle is fully retracted, rotating the shaft leaves the tip on the axis. Would that test the formula?

**ChatGPT:** It would conceal a rotation error. Hold insertion fixed at 50√2 mm. This gives r = 50 mm and a reference tip at (0, −50, 50). Change just the shaft settings and predict the three results:

| Shaft settings (t, θ) | Expected tip in mm |
|---|---|
| (5 mm, 0°) | (0, −50, 55) |
| (0 mm, +atan(7/24)) | (14, −48, 50) |
| (−5 mm, −atan(7/24)) | (−14, −48, 45) |

**Student:** Where did 14 and 48 come from?

**ChatGPT:** Double the 7–24–25 right triangle. That gives sin θ = 14/50 and cos θ = 48/50. The angle passed to the Python function is approximately 16.260205°. These give independent paper predictions for translation alone, rotation alone, and both together.

[Forward solver](forward.py) · [Ground-truth cases](examples.py) · [Computed tips](results/validation.txt)
