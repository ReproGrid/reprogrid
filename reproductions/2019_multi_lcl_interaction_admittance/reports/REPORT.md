# Which passive LCL mode approaches 2.51 kHz?

Table I, accepted PDF p. 16. With L1 = 1.5 mH, L2 = 1 mH and Cf = 4.7 µF the isolated lossless mode is 2.997 kHz. Adding 0.8 mH in series gives 2.567 kHz versus the reported 2.510 kHz (±20 Hz). A two-node generalized eigenproblem and a five-state circuit check independently give the shunt-network roots. Holding Cf fixed, the series model enters the frozen band for grid inductance 0.919–1.067 mH; exact target 0.991 mH.

![The contour marks all series-grid combinations that reach 2.51 kHz. With Table I’s 7 µF shunt included, the lower and upper modes separate to 2.031 and 3.605 kHz.](../figures/diagnostic.png)

The contour marks all series-grid combinations that reach 2.51 kHz. With Table I’s 7 µF shunt included, the lower and upper modes separate to 2.031 and 3.605 kHz.

Table I groups the resonance under inverter parameters and lists the grid branch separately. Its exact equivalent network or measured component values for the 2.51 kHz entry are unconfirmed. Loss, the PR integral gain and PWM timing are also needed for closed-loop comparisons.

## 中文结果

原稿第 16 页表 I 列出 L1 = 1.5 mH、L2 = 1 mH 和 Cf = 4.7 µF。独立无损滤波器的模态为 2.997 kHz；串入 0.8 mH 网感后为 2.567 kHz，超出原判据 2.510 kHz ±20 Hz。节点特征值与五状态电路交叉确认带并联电容的两支模态。固定 Cf 时，串联模型的网感在 0.919–1.067 mH 才能进入容差带，中心值对应 0.991 mH。

等值线给出串联网感模型达到 2.51 kHz 的参数组合。加入表 I 的 7 µF 并联电容后，两支模态分别位于 2.031 和 3.605 kHz。

表 I 将谐振频率列在逆变器参数栏，网侧元件另列。与 2.51 kHz 对应的具体等效网络及实测元件值尚未确认；闭环对照还缺损耗、PR 积分增益和 PWM 时序。

[An Interaction-Admittance Model for Multi-Inverter Grid-Connected Systems](https://doi.org/10.1109/TPEL.2018.2881139)
