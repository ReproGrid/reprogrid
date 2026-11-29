# Reconstructing the operating point for two Nyquist tests

Fig. 4 and Fig. 6(a), accepted PDF pp. 2–3. Reading voltage and power before the 1 s event gives approximately 1.000 pu PCC voltage and active injection, with positive reactive injection 0.355 pu. The weak-grid pole has real part +3.324 s⁻¹ and oscillates at 5.227 Hz, inside 5.0 ±0.3 Hz. A conjugate pair lies in the right half-plane. With Rg/Xg = 0.1 unchanged and Xg = 0.5 pu, the dominant real part is −4.077 s⁻¹. State eigenvalues, aggregate-admittance zeros and determinant Nyquist counts give consistent stability results.

Use Python 3.12 and install the dependencies, then run

```sh
python -m pip install -r requirements.txt
python src/reproduce.py
```

The program regenerates `results/diagnostic.json` and `figures/diagnostic.png`. Original comparison values and tolerances are preserved in `inputs/frozen.json`. See the [full report](reports/REPORT.md) for the numerical method and remaining evidence gaps.

原稿 PDF 第 2–3 页图 4、图 6(a) 中，1 s 事件之前的 PCC 电压、有功注入约为 1.000 pu，无功注入约为 +0.355 pu。弱网下主模态实部为 +3.324 s⁻¹，振荡频率为 5.227 Hz，落入原判据 5.0 ±0.3 Hz，且确有一对右半平面根。保留 Rg/Xg = 0.1，改为 Xg = 0.5 pu，主模态实部为 −4.077 s⁻¹。状态特征根、总导纳零点及 Nyquist 行列式环绕计数相互吻合。

[Admittance-Based Stability Analysis: Bode Plots, Nyquist Diagrams or Eigenvalue Analysis?](https://doi.org/10.1109/TPWRS.2020.2996014)
