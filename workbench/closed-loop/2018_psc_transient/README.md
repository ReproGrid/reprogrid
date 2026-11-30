# Closed-loop workbench study

Type I gives measured terminal angles of 26.428° / 60.505° before and after opening and 26.425° / 60.476° on the finer grid. Both meet ±0.05° below the 1.8 pu current limit. The original per-unit Type II static model gives 108.195° and 0.58027 s. Full circuits cover 0.5 s, 0.7 s and uncleared faults with power and angle windows read from Figs. 9–10.

Line losses, contact arcs, power filtering, inner loops and current-limit release logic are unavailable. Lossless dynamic line currents with instantaneous power give a RHP pair. Type II overcurrent, pole slips and grid dependence are reported separately. The rounded Table III SI data give about 0.975 s; joint within-digit variations can recover 0.58 s. Original hardware remains unverified.

工况 I 用变流器、电压反馈和两条实体支路测得开断前后相角 26.428° / 60.505°，半步长 26.425° / 60.476°，均通过原 ±0.05°，电流低于 1.8 pu。工况 II 的原标幺静态模型给出 108.195° 和 0.58027 s。完整电路分别复跑了 0.5 s、0.7 s 和持续故障，并核对了图 9、10 的功率与相角。

真实线路电阻、开关燃弧、功率滤波、内环及限流退出逻辑未公开。保留真实电感电流时，无损且瞬时测功率的基准有一对右半平面极点。工况 II 的跨阈值、整周滑移和双步长差异均单列。表 III 的 SI 值给出约 0.975 s，在若干电感末位舍入范围内可得到 0.58 s；原台架未验证。

Tables I and III, Figs. 3–4 and 9–10. Three-phase converter and actual R-L line currents, measured power, two contacts on the faulted branch, voltage-loop / vector-current sensitivities, original disturbance at 3 s and 0.5 / 0.7 s clearing.

[Paper](https://doi.org/10.1109/tie.2018.2875669) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.

See [derivations and measurement definitions](DERIVATIONS.md) for line-state stability, operating points, current-limit scope and figure-window comparisons.
