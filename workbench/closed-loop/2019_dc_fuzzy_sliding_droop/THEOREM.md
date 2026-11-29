# Reaching condition in Theorem 2

The public author manuscript defines its integral sliding variable in (25), requires a nonsingular product of the sliding row and input matrix, and gives the control input in (36). Take one normalized rule with weight one, or any collection of identical rules with weights summing to one. Set A = −1, B = 1, K = 0. The plant is controllable and its assigned nominal pole is −1. Both examples use the paper's positive gains 13 and 1.3.

For this scalar plant, (25) becomes s = C(x + ∫x dt). Its derivative is C(u + f). Substituting (36) gives u = −D − 13s − 1.3 sign(s).

* With C = −1, f = D = 0 and s(0) = 0.1, the positive branch has s(t) = 0.2 exp(13t) − 0.1 for all t ≥ 0. The trajectory moves away. Exactly the same surface equation holds for f = D = 1.
* With C = 1, D = 1 and constant f = −1, the negative branch has ds/dt = −13s − 0.7. Starting from s = −7/130 leaves the surface variable fixed there. In an independent 1 Ω, 1 H circuit the controller supplies +1 V and the disturbance −1 V. The terminal voltage is zero, the initial current decays as exp(−t), and current plus its time integral stays −7/130.

The circuits implement the sampled law with measured current. Complementary evidence includes two control clocks and two electrical integration steps. The exact continuous-time certificates establish the infinite-time statements. The result applies to the stated general guarantee. The particular fuzzy rule base, tabled power-sharing ratios, and PSIM implementation have separate evidentiary requirements.
