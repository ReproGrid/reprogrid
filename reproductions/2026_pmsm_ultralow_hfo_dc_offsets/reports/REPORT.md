# Low-speed stability of a surface-PMSM flux observer

For 14 pole pairs and an observer natural frequency of 30 rad/s, the conventional PI branch crosses marginal stability at 20.46278 rpm, inside the frozen ±1 rpm band around the paper’s approximate 20 rpm.

## Experimental conditions and method

Manuscript p. 6 describes the approximately 20 rpm boundary for the surface-mounted machine. We checked the printed equation regions on pp. 5–7 and Table V. The reproduced quantity is the local pole crossing for constant positive rotor speed. We sweep natural frequency from 15 to 45 rad/s while holding the damping ratio at 0.707. An eigenvalue solve checks the algebraic boundary. For the adaptive branch at 30 mechanical rpm, the independently evaluated state determinant matches substitution in the general coefficient expression. The different positive constant printed in the special case changes its numerical magnitude without changing the sign test.

## Scope and open question

Substitution of Eq. (48) in Eq. (47) gives the square of electrical speed for the adaptive constant term. Eq. (49) lists twice that value. Both are positive at nonzero speed. Bench ADC offsets, dead time and zero-speed operation were not replayed.

## 中文结果

在 14 对极、自然频率 30 rad/s 的模型中，普通 PI 观测器的稳态局部稳定阈值为 20.46278 rpm，符合原文约 20 rpm 和既定 ±1 rpm 容差。

自适应分支把式 (48) 代回式 (47) 的常数项为转子电角速度平方；式 (49) 印为两倍。两者在非零转速同为正。这里未重放台架 ADC 偏置、死区或零速轨迹。

[Source paper](https://doi.org/10.1109/TTE.2026.3664801)
