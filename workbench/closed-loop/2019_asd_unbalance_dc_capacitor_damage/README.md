# Closed-loop workbench study

For a constant 500 h exposure, the published lifetime and nonlinear-damage laws give damages of 1/1600 and 1/400 at 85 and 95 °C. The inverse in Eq. (10) maps this +10 °C change to −10 ln(4) °C, strictly between −13.863 and −13.862 °C. At a single unchanged temperature, doubling exposure also changes the printed inverse. Two exact tests isolate the temperature-recovery step of the workflow.

The result concerns Eq. (10) under the stated definition of cumulative damage. Earlier mission damage can be carried into Eq. (9) by using an equivalent previous duration. Correct Fig. 10 case labels are balanced, 3% magnitude and 3% phase-angle unbalance. The camera surface temperatures, absolute B1 lifetimes and Monte Carlo distribution remain unverified. The six physical drive projects use a declared replacement motor and controller because the author manuscript omits their parameters.

同为 500 h 恒定应力，按原寿命式和非线性损伤式，85 与 95 °C 分别产生 1/1600 和 1/400 的损伤。式 (10) 将实际 +10 °C 的温差算成 −10 ln(4) °C，严格落在 −13.863 至 −13.862 °C。保持温度相同、仅将时长加倍，也会改变式 (10) 的回算温度。这两项严格检验定位到流程中的等效热点温度反解。

结论适用于以累计损伤为输入的式 (10)。若式 (9) 的前一时长是含历史的等效时长，可保留先前损伤。图 10 原三个试验为平衡、幅值不平衡 3%、相位不平衡 3%。缺少热像外壳与内部热点的对应关系、完整寿命分布和原电机控制参数，六个电路工程采用明示的替代电机和调节器，实测温升及 B1 绝对寿命仍待核实。

Aalborg University author manuscript Eqs. (4), (6), (7) and (10), PDF pp. 5–7. At rated capacitor voltage, L0=5000 h, T0=105 °C, p2=10 °C, take an admissible nonlinear exponent q=2. The electrical witness independently tests 5 kW on a six-diode front end feeding the two physical capacitor banks and a 5 kHz motor drive under the three Fig. 10 grid conditions.

[Paper](https://doi.org/10.1109/TPEL.2018.2863701) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py --check` for the signed temperature change and `python3 duration_check.py` for equal-damage and fixed-duration comparisons. Both use the Python standard library. See [Proof and scope](THEOREM.md).
