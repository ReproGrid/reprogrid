# Closed-loop workbench study

At 96 V, 3,600 rpm and 53 N·m command, the normalized voltage integrals decrease from m = 0.6 to 0.9 at all four carrier frequencies. At 10 kHz the eddy factor falls from 2.129 to 1.418 and the anomalous factor from 1.480 to 1.208. Half-step runs and a second independent winding model have the same direction.

Fig. 13 measures total core watts. Original winding values, digital material coefficients, thermal impedances, local flux and carrier implementation are unavailable. Two independently specified windings realize the operating points. Verification covers the normalized voltage-integral trend; the |v|^1.5 moment differs from the Eq. (21) multiplier. Absolute watts, temperatures and the complete multiphysics model remain open.

在 96 V、3600 rpm、53 N·m 指令下，四组载波均验证调制度从 0.6 到 0.9 时两项归一化电压积分下降。10 kHz 下涡流项从 2.129 降到 1.418，附加损耗项从 1.480 降到 1.208。半步长及第二组独立绕组参数同方向。

图 13 测量的是总铁损 W，原样机绕组参数、数字材料系数、热阻、局部磁通与载波策略未公开。使用两组独立绕组构造原工况；这里只核实式 (14)–(21) 对应的归一化电压积分趋势。附加损耗按 |v|^1.5 积分后与式 (21) 系数有差异。未验证绝对瓦数、温升或完整多物理模型。

Table I 96 V, 8 poles, 3600 rpm and 53 N m, Fig. 13 m=0.6/0.7/0.8/0.9 and 5/10/15/20 kHz. The six-device VSI drives a physical salient machine with an independent dq current regulator. Eqs. (14)–(21) voltage moments are measured over four electrical periods per plateau.

[Paper](https://doi.org/10.1109/tte.2026.3677090) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
