# Initial growth of the proposed large-signal Lyapunov function

The electrical dynamics in Eqs. (15)–(17) are Φ = ((U−ri−u)/L, (i−P/u)/C). In Eqs. (18)–(21) the printed candidate is V = ΦᵀHΦ. Table II gives U = 200 V, r = 0.048 Ω, L = 50 µH, C = 25 mF. Eqs. (22)–(23) give local equilibrium conditions. The two tests below address the subsequent large-signal proof. Each starts inside the stated 180–220 V band. Both high-voltage equilibria also lie in that band.

**Pointwise H.** With P = 65 kW, i = 0 A, u = 200 V, Φ = (0,−13000). The quadratic term from Eq. (19) is −169000000. Along the actual circuit flow the matrix from Eq. (21) varies with voltage. Adding ΦᵀḢΦ gives the exact derivative 5997671420000000000/6809385361, approximately +8.808×10⁸ in the paper’s state coordinates.

**H fixed at the high equilibrium.** With P = 118750/3 W and equilibrium voltage 190 V, fix H at that operating point. Start instead at i = 375 A, u = 182 V. The first component of Φ is zero, the second equals 1720000/273. The actual local Jacobian at 182 V differs from that at 190 V. The derivative of the fixed-H function equals 245556640254400000000/4834329025617, approximately +5.079×10⁷. No derivative of H enters this test.

The first program differentiates the closed-form matrix along the vector field with exact rational arithmetic. The second reconstructs H from three simultaneous Lyapunov equations, derives its motion from a differentiated linear system, and computes terminal acceleration independently. The candidate fails to decrease for each tested interpretation. This limits the proposed proof. Local equilibrium stability and the subsequent trajectory of each converter require separate tests.
