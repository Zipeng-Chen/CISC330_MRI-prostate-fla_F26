# Q1. MRI-to-robot transform

*Reconstructed project Q&A based on the implementation and its ground-truth cases.*

## Step 1 — Which way does the transform go?

**Student:** I have three marker centres from MRI and three coordinates from the robot drawing. Which set do I put on the left of the registration calculation?

**ChatGPT:** Think about the point you want to transform next. It starts in MRI. The ordered MRI observations are the source, and the known coordinates in the current robot frame are the destination. In millimetres, those are M1 = (0, −60, −100), M2 = (0, 0, −100), and M3 = (0, −10, −20). Match the labels before fitting.

**Student:** If the shaft has already moved, can I pass the registered target straight into inverse kinematics?

**ChatGPT:** Registration gives coordinates relative to the moving shaft. The inverse solver expects coordinates relative to the fixed home frame. Apply the current shaft pose to the registered target first. At shaft home that extra transform is the identity.

## Step 2 — Can three coplanar markers determine a 3D rotation?

**Student:** All three robot markers have x = 0. How do we know which way the third axis points?

**ChatGPT:** M2 − M1 and M3 − M1 are independent edges of a triangle. Their cross product fixes its oriented normal. Three collinear markers would leave rotation about the line ambiguous. The code checks for that degeneracy.

**Student:** What prevents the SVD from returning a mirror image?

**ChatGPT:** Centre both sets and form the cross-covariance from MRI rows to robot rows. With its SVD written as UΣVᵀ, use R = V diag(1, 1, det(VUᵀ)) Uᵀ. Then t = mean(robot) − R mean(MRI). The determinant correction gives a proper rotation, and the translation maps one centroid onto the other.

## Step 3 — What would catch a reversed transform?

**Student:** In the translation case, the scanner sees the robot shifted by (10, −5, 7). For M1 it reads (10, −65, −93). What should I predict before running the code?

**ChatGPT:** The returned translation must be (−10, 5, −7). Add that to the observed M1 and you get (0, −60, −100). Identity alone cannot distinguish the two transform directions.

**Student:** Why include a rotation-only case and a combined case?

**ChatGPT:** The quarter turn about x checks axis signs. The combined case checks whether the translation is undone in the right frame. Its predicted inverse rule is (X, Y, Z) → (Y + 6, Z − 4, X − 8). Try MRI M1 = (−92, −6, −56): it gives (0, −60, −100) again. The tests compare the entire matrix and all three transformed markers. The largest recorded residual across the cases is about 2.14 × 10⁻¹⁴ mm on these ideal inputs.

[Paper cases](examples.py) · [Registration tests](test_registration.py) · [Numerical results](results/validation.txt)
