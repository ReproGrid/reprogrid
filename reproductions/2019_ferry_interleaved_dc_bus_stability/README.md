# Duty convention and capacitor ripple in the ferry DC bus

PDF pp. 4, 6 and 8, Fig. 3, Sec. III-C and Table II. With a 650 V source, 750 V bus, 8 kHz switching and 300 kW total load, the two complementary definitions of d give 5.778 and 0.889 mF in the sizing expression. Only the high-side convention with total bus current reaches the frozen 0.87 ± 0.03 mF band. Independent switched-charge integration gives 0.889 mF for coincident gates and 0.205 mF for three interleaved gates at the same unconstrained power.

Create a Python 3.12 environment in this directory, then run

```sh
python -m pip install -r requirements.txt
python src/reproduce.py
```

The command regenerates `results/diagnostic.json` and `figures/diagnostic.png`. The earlier checkpoints and frozen tolerances are preserved in `results/prior-comparisons.json`. Full scope and limitations appear in [the report](reports/REPORT.md).

At 300 kW even a lossless converter needs 461.5 A and exceeds the stated 320 A discharge limit. The four converter capacitors are not the three interleaved branches. The actual per-converter sizing current, gate convention and battery operating trace have not been confirmed. The switched example omits ESR, dead time and semiconductor losses.

[Coordinated Control of a Hybrid-Electric-Ferry Shipboard Microgrid](https://doi.org/10.1109/TTE.2019.2928247)

## 中文说明

原稿 PDF 第 4、6、8 页的图 3、III-C 节和表 II 分别给出三相交错拓扑、每个前级的电容估算及四个变流器的总电容。650 V 电池、750 V 母线、8 kHz、总负载 300 kW 时，两种互补开关占空定义代入选型式分别得 5.778、0.889 mF。高侧占空配合母线总电流时才落入原判据 0.87 ± 0.03 mF。独立积分的三支路总电荷在同相开关时需要 0.889 mF，交错时需要 0.205 mF；此处未施加电池限流。

300 kW 在无损条件也要 461.5 A，超过表列 320 A 放电限制。四个变流器的电容和三条交错支路是两个不同层次。各变流器用于选型的电流、实际门极占空定义与电池运行轨迹尚缺，纹波算例省略 ESR、死区及半导体损耗。
