# Closed-loop workbench study

Four inverters supply two loads. Secondary control starts at 2 s. Load 2 disconnects at 7 s and returns at 12 s. Only the periodic baseline in Table II is scored. DG1 sends frequency every 5 ms. Both electrical steps give 800 sends on (2, 6] s against 799 reported, within the archived ±1 count. Excluding both endpoints gives 799.

Trigger thresholds, power filters and inner loops are incompletely specified. With our LC model, DG1 sends voltage, frequency and power 84, 12 and 24 times on the finer grid, versus 223, 9 and 21 reported. Post hoc choices match two counts while other nodes differ. Event performance, switching and hardware remain unverified.

四台逆变器经线路接入两组负荷。2 s 启动二次控制，7 s 切除负荷 2，12 s 恢复。仅核对表 II 的定期通信基准。DG1 每 5 ms 发送一次频率，两种电气步长在 (2, 6] s 均发送 800 次，原表 799 次，归档容差 ±1 次。两端都不计时为 799 次。

事件触发的阈值、功率滤波器与内环未给全。独立 LC 方案下 DG1 电压、频率、有功分别发送 84、12、24 次，原表为 223、9、21 次。事后反求能匹配前两项，其他节点仍有偏差。事件方法、开关及硬件未验收。

## One scored comparison

Table II on PDF p. 10 and Section V-C. In lc_periodic both 31.25 and 15.625 µs electrical steps produce 800 DG1 frequency sends on (2, 6] s. This is the archived convention for 008-06. The printed count is 799, with absolute tolerance 1 in the earlier comparison record. Its registration date is unknown. The open interval contains exactly 799 grid points. The initial broadcast at 2 s is excluded in either case. The periodic count depends on the communication clock and cannot establish the event algorithm's performance.

## Circuit and data

Table I and Fig. 5 give 380 V line RMS, 50 Hz, four DG units, generator and line impedances, a path communication graph and two loads. DG1 alone receives the leader. The three channels are voltage, frequency and droop-weighted active power. Equations (1) to (6), (13), (18), (22), (25), (27), (30), (34) and (36) govern the control. Phase-peak alpha-beta measurements use the 1.5 power factor for the coordinate convention. Currents are averaged over consecutive samples, multiplied by the sampled voltages, then filtered. The reactive correction integrates the change of filtered Q. Primary control runs before 2 s. Disconnect the second load at 7 s and reconnect at 12 s.

The balanced averaged bridges use split ±400 V rails and independent RL loads sized from rated power. The lc_ cases add a 0.6 mH inductor with 0.035 ohm resistance and a 220 µF capacitor per axis. A voltage loop with 0.25 proportional gain and capacitor-current damping of 2 ohms drives each bridge. Other cases assume ideal tracking. The standard LC control tick is 125 µs. A secondary command latch delays actuation by four control ticks. Neither filter parameters nor gate and protection details have been verified against an original implementation. The initial phasors neglect the added inner loop. The settled working point is measured separately before 2 s.

NETV, NETW and NETP implement the three channel graphs. Each sample tests the squared-error guard against the previous message snapshot with a 1e−15 numerical floor. The recheck variant resolves simultaneous updates for up to four rounds. Scope samples precede the command edge. Differences between consecutive counters thus apply at the left endpoint. NW1 is the actual held frequency transmit counter for DG1. SUMW packs the three other counters as N2 + 4096 N3 + 16777216 N4. The other two channels follow the same convention.

## Unscored sensitivity

With α = 0.5, β = 0.25 and a 20 ms power filter, the LC event circuit gives DG1 voltage, frequency and power counts of 83, 12 and 24 on the main grid and 84, 12 and 24 on the refined grid. The last two voltage and power rows in the archive have no tolerance. The frequency count of 12 differs from 9 by more than the archived one-count band for the assumed model. Retain all of these as diagnostics. The four voltage and frequency windows from Fig. 6 also depend on model choices. See comparisons.json for both step sizes and all eight archived rows.

With the ideal inner loop, sweeping voltage α over 15000 values at the same β gives 223 sends at 0.07787. At frequency α = 0.8 the count is 9. In inverse_D, power α = 0.75 gives 22. The other three voltage counts are 266, 266 and 161 against 221, 200 and 49 in Table II. These are fitted examples. They do not identify the original parameters.

## Trigger semantics

A root-only implementation of Eqs. (17) and (18) can miss a threshold jump. The exact witness uses one undirected link, node 1 pinned, unit gain, α = 49/80 and β = 5/21. Start with frequency offsets (1, −1/2). After 1/4 s the first update to 3/8 lowers the second threshold from 1/2 to 7/24. The error is 3/8. No equality occurs at node 2. If it does not send, the first held value at update n is −1/4 + (5/4) 2^(-n). The second slope remains above 1/4 and its threshold decreases. On receipt, checking for a nonnegative guard instead makes node 2 send −1/8 and restores two negative guards. This is a conditional example about equality semantics. It does not establish how the authors implemented their controller.

式 (17)、(18) 若只捕捉等号，邻居更新可跳过门限。两节点仅 1 号钉扎，单位增益，α = 49/80、β = 5/21，频率偏差从 (1, −1/2) 起。1/4 s 时节点 1 更新到 3/8，节点 2 误差为 3/8，门限从 1/2 降到 7/24。若漏发，则节点 1 保持值趋于 −1/4，节点 2 斜率始终大于 1/4。若收包后对非负触发函数立即重检，节点 2 发出 −1/8，两处判据均恢复为负。此例只限定等号的实现方式，未判定原程序存在漏发。

Run python3 analyze_release.py for the analytical checks. With NumPy, Node and the PHIL location configured, use python3 analyze_release.py --replay to regenerate all comparisons.

[Paper](https://doi.org/10.1109/tii.2017.2784561) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
