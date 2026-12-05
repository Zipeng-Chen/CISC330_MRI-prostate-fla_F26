# Q3. Inverse kinematics

*Reconstructed project Q&A based on the implementation and its ground-truth cases.*

## Step 1 — What can we recover from the target's x and y coordinates?

**Student:** The target is (x, y, z) in the fixed home frame. Which joint can I solve for first?

**ChatGPT:** Find r = √(x² + y²), the distance from the target to the shaft axis. The 45° needle gives equal transverse and axial projections. Its insertion is d = √2 r, and its contribution to z is r. The shaft therefore supplies the remaining translation t = z − r.

**Student:** Why does the code use atan2(x, −y)?

**ChatGPT:** At zero rotation the guide points toward −y. Its transverse coordinates after rotation are x = r sin θ and −y = r cos θ. Passing those two quantities to atan2 recovers the signed angle in the correct quadrant. The function returns it in degrees.

## Step 2 — Can I predict a combined case without calling the forward solver?

**Student:** Take the target (−14, −48, 45) mm. What joints should I write down first?

**ChatGPT:** Since 14² + 48² = 50², r = 50 mm. The required insertion is 50√2 ≈ 70.710678 mm. The shaft must translate 45 − 50 = −5 mm. The negative x puts the rotation at −atan(14/48) ≈ −16.260205°. The function returns **(translation, rotation, insertion)** in that order.

**Student:** Could inverse and forward both use the wrong sign and still return the original target?

**ChatGPT:** Yes. That is why the test compares the recovered joints with the independent hand prediction first. It then sends those joints through forward kinematics. The recorded round-trip error for this case is about 1.78 × 10⁻¹⁵ mm.

## Step 3 — What happens on the shaft axis or at a joint limit?

**Student:** If I request (0, 0, 12), how can a tip on the axis determine the rotation?

**ChatGPT:** Every shaft angle gives the same tip at zero insertion. The solver returns the representative solution (12 mm, 0°, 0 mm). The on-axis test checks that convention explicitly.

**Student:** Does receiving a joint tuple guarantee that the phantom target is reachable?

**ChatGPT:** The inverse solver gives a geometric solution. Part B must also check gland membership and the permitted joint ranges. It must supply the target in the fixed home frame, especially when registration was collected after a shaft motion.

[Inverse solver](inverse.py) · [Inverse and round-trip tests](test_inverse.py) · [Recorded results](results/validation.txt)
