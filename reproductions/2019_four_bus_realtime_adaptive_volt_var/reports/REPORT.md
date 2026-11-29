# Alternating convergence in the four-bus Volt–VAR outer loop

The closed-switch matrix on manuscript p. 7 gives +0.73405 and −0.56505. The first agrees with +0.73 ± 0.01. Both magnitudes are below one, supporting local convergence of this linear iteration.

## Experimental conditions and method

We visually checked the displayed matrix and its signed eigenvalue labels immediately after the Fig. 11(c) discussion. Its determinant is −0.414778. Both eigenvalues are real because the off-diagonal entries have the same sign. Scaling the two cross terms from zero to 112% tests their role in convergence. The two-by-two roots are monotone in each diagonal entry and the product of the off-diagonal entries over the rounding box, so its 16 corners bound both modes. A dense eigensolver checks the characteristic-polynomial roots. The trajectory plot joins discrete error iterates from illustrative normalized initial errors.

## Scope and open question

The text lists +0.56 for the second mode. Allowing ±0.0005 on every printed entry keeps this root between −0.56604 and −0.56406. An unrounded matrix and measured error trajectories are unavailable.

## 中文结果

按原文第 7 页列出的闭环矩阵，重算特征值为 +0.73405 和 −0.56505。第一项符合 +0.73 ± 0.01，两项模长均小于 1，支持该线性外环的局部收敛。

原文第二项写作 +0.56。将矩阵每项按末位 ±0.0005 放宽，第二模态仍在 −0.56604 至 −0.56406 之间。原始未舍入矩阵和实测误差轨迹尚缺。

[Source paper](https://doi.org/10.1109/TSG.2018.2840965)
