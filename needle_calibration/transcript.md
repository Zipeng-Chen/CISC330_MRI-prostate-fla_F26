# Q5. Needle calibration: angle and lateral deflection

*Reconstructed project Q&A based on the simulation, estimator, and validation cases.*

## Step 1 — How can we tell needle bending from shaft motion?

**Student:** All four markers can move in MRI when I translate or rotate the shaft. Which motion actually measures bending?

**ChatGPT:** M1–M3 are rigidly attached to the shaft. Use them to register each scan into the current robot frame, then apply that transform to the observed tip marker M4. Now you can compare M4 across sweeps in a common shaft-relative frame. Including M4 in the rigid fit would let the bending needle influence the reference frame.

## Step 2 — Why use 1.25 mm insertion steps?

**Student:** The needle spins once every 5 mm. Would recording at 0, 5, 10, …, 50 mm capture the motion?

**ChatGPT:** Every observation would have the same spin phase. A 1.25 mm step advances the spin by a quarter turn, so the lateral offset is seen in four directions. The simulation takes 41 readings from 0 through 50 mm at each of three shaft settings: (0 mm, 0°), (5 mm, 15°), and (10 mm, 30°). That gives 123 four-marker observations.

## Step 3 — How can the estimator find the angle without being told it is 45°?

**Student:** If I draw a line from the origin through the deepest M4 reading, won't that give the needle axis?

**ChatGPT:** The deepest reading also has the largest bend. Instead, write each measured tip as qᵢ = dᵢu + eᵢ. Here u is the unit central direction, dᵢ is the encoder depth, and the simulated bending offset eᵢ is perpendicular to u. Taking a dot product gives qᵢ · u = dᵢ. Fit that equation across the registered observations, normalize the direction, and measure its angle to +z.

**Student:** So which inputs does the estimator actually see?

**ChatGPT:** Encoder depths and measured MRI coordinates of M1–M4. The true direction and bending coefficient are inputs to the simulator only. The estimator relies on the model assumptions that the central line passes through the robot origin and the axial projection follows the recorded depth.

## Step 4 — What distance should the plot show?

**Student:** Should I plot the distance from the robot origin to the tip?

**ChatGPT:** That includes the insertion itself. Project qᵢ onto the fitted unit axis, subtract that projection, and plot the length of the remaining perpendicular component against depth. For the supplied law, 25 mm predicts 0.001 × 25² = 0.625 mm and 50 mm predicts 2.500 mm.

**Student:** What would convince me the code recovered the values rather than just repeating the simulator settings?

**ChatGPT:** Compare every measured deflection with its independent prediction. The nominal run returns 45.00° and 0.001 mm⁻¹. The test also repeats the calculation with a 38° guide and a 0.0007 mm⁻¹ coefficient, then with a straight needle and zero coefficient. These are noiseless simulations; the agreement measures recovery under that model.

[Estimator](calibration.py) · [Recovery tests](test_calibration.py) · [Plot generator](demo.py)

From the repository root, run `python -m needle_calibration.demo` to generate the plot and CSV in `needle_calibration/results/`.
