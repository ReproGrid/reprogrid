# Closed-loop workbench study

How do four inverters share the load as PV capacity changes? We corrected our Fig. 7 model by removing an extra N3–N4 feeder and repairing three line impedances. We also restored the 8% row omitted from an earlier data file. Three-phase port currents and controller voltage drops recover the Eq. (23) virtual resistance. Of 14 Table I comparisons, 12 meet the archived ±0.00055 pu tolerance. At 100% the table gives 0.0254 versus 0.0245 applied. At 8% it gives 0.4376 versus 0.4385. Both fit residuals remain visible.

Table I uses Eq. (22) at 47 Hz. Eq. (23) is a fit. The inner-loop gain bases and operating frequency remain uncertain. Our independent simulation uses Fig. 11 timing, averaged bridges, stiff DC sources and per-unit gains. At 5% capacity DG1 averages 330.2 W before loading and 362.8 W afterwards. The 6.4 kW nominal resistor draws only 5.72 kW in the latter window. PV boost dynamics, rectifier control, original waveforms and hardware remain unverified.

四台逆变器在光伏容量变化时如何分担负载？我们按图 7 更正了自己的馈线模型，去掉多接的 N3–N4 支路，修正三条线路的阻抗，并补回旧数据文件漏掉的 8% 容量点。用三相端口电流与控制器压降反算式 (23) 的虚拟电阻。按归档容差 ±0.00055 pu，表 I 的 14 项中有 12 项符合。容量 100% 时原值 0.0254，复算 0.0245。容量 8% 时原值 0.4376，复算 0.4385。两项均保留为拟合残差。

表 I 按式 (22) 在 47 Hz 计算，式 (23) 是近似式。我们尚未确认内环增益基值和运行频率。上图按图 11 的时序做独立仿真，采用平均桥、理想直流源和标幺增益。容量为 5% 时，DG1 在投载前后的平均有功为 330.2 W 和 362.8 W。额定 6.4 kW 的替代电阻在该窗口只吸收 5.72 kW。光伏升压级、整流器控制、原始波形与硬件均未验证。

## Replay and interpretation

Set REBUILDIEEE_EMT_STUDIO to a compatible PHIL installation. Run `python3 analyze_release.py --replay` with NumPy and SciPy. The analysis checks both waveform hashes and rebuilds the comparisons from the serialized circuits. The two time steps are 1/42000 and 1/84000 s.

* **map** applies all 14 ratios as a commissioning sequence. Each source row is checked once. The step times of this sweep are independent of Fig. 11. The two filter states are reconstructed from sampled terminal currents and fitted to the vector voltage drop. The inverse minimax fit in comparisons.json reduces the largest residual to 0.000503 pu. It is never used for acceptance. None of the 54 Eq. (22) parameter combinations reconstruct all of Table I. The frequency inferred from the slope alone cannot establish the offset.
* **sharing** uses Fig. 11 event times only. DG1 changes at 2, 4, 6 and 8 s. A resistor is connected at N1 at 7 s. Two 200 ms windows start at 6.7 and 7.7 s. The maximum change in the 24 window means on step halving is 0.456 W. These are numerical checks only. A three-phase averaged bridge can exchange power with the stiff supply in both directions. No PV power limit is enforced.
* **Model boundary** The four corrected feeder pairs are 12, 13, 23 and 24. Fig. 7 gives 0.3, 0.2, 0.5 and 0.15 ohm with 2, 0.8, 1 and 2 mH respectively. Table II gain numbers are interpreted in per unit for this implementation. The independent 0.005 pu series loss, 0.15 s soft start, sampling filter, delay and ideal DC links are not identified author settings. Gain scaling changes the dynamic response. No hardware or general stability inference is made.

[Paper](https://doi.org/10.1109/tie.2020.3022524) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
