# Closed-loop workbench study

The editable model closes the frequency-injection and reactive-power outer loop with the Fig. 6 AC equivalent and physical resistive DC feeders. After the Table I Case I load step from 1.2 to 1.8 kW, the three stated coupling-filter trials and a constant-power DC sensitivity give approximately 49.1 Hz at 2.5 s. The resistor trials meet the registered 1:2 current-sharing tolerance.

Ideal inner voltage tracking is used here. The separate R–L carrier dynamics and averaged boost implementation with a declared measurement filter have yet to reproduce Fig. 8. At high X/R, adopting the emitted-power convention of Fig. 6 and subtraction in Fig. 3(b.3) gives a +194.16/s reduced pole at the stated 20 rad/s bandwidth. Reversing P gives negative real parts in that reduced pair. The original power polarity, BPF/dq filters and digital implementation remain open.

按图 6 交流等效与直流实际电阻馈线闭合论文频率注入及无功耦合外环。在表 I 案例 I 的 1.2→1.8 kW 负荷变化后，三个声明的滤波截止频率及恒功率直流负载对照在 2.5 s 的共频均约 49.1 Hz，电阻负载的电流比均满足原登记 1∶2 容差。

本包采用理想内电压跟踪。加入实际 R–L 载波动态及声明的测量滤波后，完整平均升压支路尚未复现图 8。高 X/R 下如沿用图 6 的注入有功正方向与图 3(b.3) 的减号，降阶模型在声明的 20 rad/s 截止频率有 +194.16 s⁻¹ 根，反向定义 P 后降阶根实部为负。原功率极性、BPF/dq 及实际数字控制需要原工程确认。

The two 400 V regulated DC sources and 0.2 Ω DC feeders are explicitly wired to the load. The algebraic AC equivalent in Fig. 6 is implemented by two orthogonal circuits using the 0.2+j0.032 Ω line admittance and cross transconductances. Measured AC terminal voltage and current calculate reactive power, and measured DC current sets the injection frequency. The ideal sources approximate fast regulation in Sec. II-D. The original 1.2 to 1.8 kW load step is at 2 s. Three declared filter cutoffs of 20, 50 and 100 rad/s and a constant-power DC sensitivity are retained because the source does not specify G(s). The original source readback is 49.1 Hz at 2.5 s (±0.015 Hz) with resistor current ratio 2 (±0.03). Electrical steps of 5 and 2.5 µs share a 50 µs outer simulation clock. Separately halving the controller clock to 25 µs preserves the comparisons. Use `python3 analyze_release.py protocol.json --independent-only` with NumPy and SciPy for the independent nodal and sign calculation.

[Paper](https://doi.org/10.1109/TSG.2019.2911213) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
