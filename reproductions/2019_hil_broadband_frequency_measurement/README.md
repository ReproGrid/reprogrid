# An MLBS clock and duration check

Experiment 1, accepted manuscript PDF p. 5. An 11-bit maximum-length sequence has 2,047 chips at 5 kHz. Holding each chip across four 20 kHz acquisition samples gives 2.047 s over five periods, within the original 2.0 ± 0.1 s criterion. The excited-line spacing misses 4.9 ± 0.1 Hz. The 0.489 Hz five-period FFT grid contains unexcited lines. A second-line or every-other-line readout is numerically compatible with 4.9 Hz.

Create a Python 3.12 environment in this directory, then run

```sh
python -m pip install -r requirements.txt
python src/reproduce.py
```

The command regenerates `results/diagnostic.json` and `figures/diagnostic.png`. The earlier checkpoints and frozen tolerances are preserved in `results/prior-comparisons.json`. Full scope and limitations appear in [the report](reports/REPORT.md).

The analyzer line-selection rule and raw acquisition are unavailable. The selected register polynomial generates a valid maximum-length sequence. Its phase and taps are independent of the original apparatus. No measured PLL or amplifier transfer function is recovered.

[Hardware-in-the-Loop Methods for Real-Time Frequency-Response Measurements of on-Board Power Distribution Systems](https://doi.org/10.1109/TIE.2018.2860543)

## 中文说明

原稿第 5 页试验 1 给出 11 位、2,047 码片、5 kHz 激励及 20 kHz 采样。每码片保持四个采样点，五周期共 2.047 s，落在原判据 2.0 ± 0.1 s 内。相邻激励谱线间隔超出 4.9 ± 0.1 Hz。整段 FFT 网格间隔为 0.489 Hz，其中有未激励的频点；隔线读取可得到约 4.9 Hz。

缺少分析仪选线规则和原始采样。计算采用独立的最大长度序列，未确认实验的抽头和相位，PLL 与功率放大器的实测传函仍缺。
