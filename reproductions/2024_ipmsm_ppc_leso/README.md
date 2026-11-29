# Can the 20 A current rating produce 72 N m?

Sec. II-A and Table I, accepted PDF pp. 3 and 7. At zero d-axis current the 20 A peak and phase RMS conventions produce 51.84 and 73.31 N m against 72 ± 1.5 N m. Including reluctance torque and optimizing current angle raises the available electromagnetic maxima to 53.06 and 76.60 N m. The minimum phase peak for exactly 72 N m is 26.70 A. At 157 rad/s mechanical speed, the ideal linear-SVPWM minimum bus is 587.7 V at minimum current or 509.0 V when the full 20 A RMS allowance is used.

Create a Python 3.12 environment in this directory, then run

```sh
python -m pip install -r requirements.txt
python src/reproduce.py
```

The command regenerates `results/diagnostic.json` and `figures/diagnostic.png`. The earlier checkpoints and frozen tolerances are preserved in `results/prior-comparisons.json`. Full scope and limitations appear in [the report](reports/REPORT.md).

The table labels the current in amperes without specifying peak or RMS. The nameplate torque basis, measured bus voltage, inverter drops, current limits and learned controller weights remain unavailable. These steady electromagnetic limits do not validate shaft torque, startup dynamics or the controller experiment.

[Observer-Based Prescribed Performance Speed Control for PMSMs: A Data-Driven RBF Neural Network Approach](https://doi.org/10.1109/TII.2024.3357194)

## 中文说明

原稿 PDF 第 3、7 页的 II-A 节与表 I 给出 dq 模型和电机参数。令 d 轴电流为零，20 A 峰值和相有效值口径分别给出 51.84、73.31 N·m，对照原判据 72 ± 1.5 N·m。计入磁阻转矩并优化电流角后，可用电磁转矩上限分别为 53.06、76.60 N·m。达到 72 N·m 的最小相电流峰值为 26.70 A。在 157 rad/s 机械转速和理想线性 SVPWM 下，最小电流点需 587.7 V 母线；用足 20 A 有效值时，最低为 509.0 V。

表 I 只写电流单位 A，具体峰值或有效值口径仍待核对。铭牌转矩定义、台架母线电压、逆变器压降、限流设置及学习控制器权重均缺。这组稳态电磁可达边界不能验证轴端转矩、启动瞬态或控制器台架结果。
