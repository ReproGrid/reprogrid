# Closed-loop workbench study

Four feedback-controlled buck converters drive the ten-node network. After a half-to-full load ramp, all twelve Table II voltages meet the original ±0.01 V band. The Case 6 step recovers; Case 7 crosses the low-voltage guard at about 55.12 ms. Independent elimination of Eq. (39) gives a high-voltage example in which Eq. (42) predicts one positive real pole while both current-state poles decay.

The witness tests the displayed characteristic equivalence in arXiv v2. Theorem 3’s sufficient condition needs separate analysis. Carrier timing, duty sampling and losses are independent settings. Case 6 can also cross the guard with instantaneous PWM or winding and diode loss. Post-guard trajectories, Case 5 before activation, and hardware protection remain unverified.

四台降压变换器接入十节点网络。两种参考电压下，从半负载升至额定负载后，六个负载端的电压共 12 项均通过原定 ±0.01 V 容差。原工况 6 的负载阶跃后电压恢复，工况 7 在约 55.12 ms 跨过低压判读界限。对公开稿式 (39) 独立消元，可构造一个高压工作点，使式 (42) 判出一个正实根，而电流状态模型的两根均衰减。

反例针对 arXiv v2 所印特征多项式的等价关系。定理 3 的充分条件需另行判断。开关频率、占空比取样和损耗属于独立设定；工况 6 换用瞬时比较或加入绕组与二极管损耗时也可能跌入低压区。低压界限之后的轨迹、工况 5 激活前的切换和实物保护均未验证。

Table I ten-node network, four sensed buck converters and six ideal CPLs. Reported Table II positive equilibria, Cases 6–7 load step at 50 ms, and a separate high-voltage characteristic-equation witness.

[Paper](https://doi.org/10.1109/tpwrs.2018.2849974) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` and `python3 terminal_admittance.py` for two exact checks. Run `python3 analyze_release.py` with NumPy and SciPy for the original network. See [derivation and scope](THEOREM.md).
