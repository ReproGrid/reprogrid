# Closed-loop workbench study

The criterion following Eq. (20) predicts circulating-current instability from the zeros of the two individual port-plus-cable impedances. At κv=2 each impedance has two right-half-plane zeros. Kirchhoff’s current law gives a different denominator for the interconnected current response. Its degree-23 polynomial and both standalone reference denominators have zero right-half-plane roots. Exact outward rational intervals certify all five Routh counts. The result concerns unequal ports in the printed small-signal model.

The switched circuits test a separate physical model. At κv=2 the filtered current difference stays bounded in the 3 ms observation window. At the two source high gains it grows, with 23.5/23.6 kHz for frequency control and 18.2/18.2 kHz for charge control on the two grids. Both miss the registered 3.8 and 15 kHz ±0.4. The certificate does not assess the experimental observations, common-reference sharing design, or unreported hardware dynamics.

式 (20) 后的判据用两台变换器各自端口与电缆串联阻抗的零点判定环流稳定性。取 κv=2，两支阻抗各有两个右半平面零点。由公共节点电流平衡消元，互联环流响应的 23 阶分母没有右半平面根，两台单机参考传递分母也均稳定。有理区间向外取整，五个 Routh 判定的符号均已严格核验。反例适用于印刷小信号模型中的不等支路。

开关电路为独立物理对照。κv=2 时，3 ms 观察窗内滤波电流差保持有界。两种控制在原高增益下均出现环流增长，调频控制两步长测得 23.5/23.6 kHz，电荷控制为 18.2/18.2 kHz，均超出原 3.8 和 15 kHz 的 ±0.4 kHz 容差。硬件观测、共参考均流法和未披露的实机动态不在数学反例范围。

OSTI author manuscript Sec. IV-B, Eqs. (15)–(20); unequal Table I LLC tanks and R–L cables, two independently stable frequency-control reference transfers. The common load draws 125/7 A at a pre-event bus voltage of 183992/3577 V. At κv=2, interval arithmetic encloses the Eq. (1) operating points and the Eq. (2) DC gains. The separate switching models use the original Figs. 3–4 feedback, explicit rectifiers and tank components.

[Paper](https://doi.org/10.1109/TPEL.2020.3040621) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py --check` for the rational-interval Routh certificate (Python standard library). Run `python3 nodal_pencil.py` with NumPy and SciPy for the independent nodal eigenvalue check. See [Proof and scope](THEOREM.md).
