# Closed-loop workbench study

The native 21-bus feeder, bidirectional converters and a separate bus-by-bus Newton solver converge from a flat start in master and island operation. In a second connected three-node island, the displayed conditions (9)–(13) hold, yet the first Newton iterate is exactly zero. The next current evaluation is undefined. The physical port settles at 0.366025 pu. Two rational calculations and native measurements independently check the result.

The witness applies to the norm displayed in arXiv v1 Eq. (12). The author program uses the inverse norm and withholds a guarantee in this case. Reported Table II parameters give h = 0.182643 within tolerance; the Eq. (8) power bound of 0.869072 pu misses the reported 1.2406 pu. Converter timing, inductance and inner gains are independent realizations of static power flow. The journal typesetting and hardware remain unverified.

工作台中搭建了原 21 节点馈线、双向变换器和独立的逐节点牛顿求解电路。主从和孤岛工况都从平坦初值收敛。另一个三节点孤岛满足公开稿式 (9)–(13) 所印条件，第一次牛顿迭代却精确落到 0，下一步的电流方程无定义；同一物理电路的正平衡电压为 0.366025 pu。两套有理数计算和工作台测量可独立复核。

反例限定于 arXiv v1 式 (12) 所印的范数；作者程序使用逆矩阵范数，对该反例不会给出收敛保证。表 II 参数复算 h 为 0.182643，落在原容差内；式 (8) 的功率上界为 0.869072 pu，未达到正文 1.2406 pu 的原容差。变换器时钟、电感和内环增益是静态潮流的独立实现设定。期刊排版版本与实物尚未核验。

Original Table I 21-bus feeder in master and island modes, plus a separate connected three-node island satisfying the displayed sufficient conditions with a nonsingular initial Jacobian.

[Paper](https://doi.org/10.1109/tpwrs.2018.2820430) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` and `python3 terminal_tangent.py` for two exact checks. Run `python3 analyze_release.py` with NumPy and SciPy for the original network. See [derivation and scope](THEOREM.md).
