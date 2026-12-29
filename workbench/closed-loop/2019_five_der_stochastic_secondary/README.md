# Closed-loop workbench study

Use Fig. 7 with DG4 and its communication links offline from 3 to 3.5 s. DG5 loses the reference path in G1 and receives directly from DG3 in G2. The two derived graph targets are 1 and 0 unpinned modes. The 100 and 50 µs electrical grids both give 1 and 0 at zero archived tolerance. Keeping the relay leaves zero in either graph.

Only the conditional graph implications are checked. The original relay policy is unknown. Impedances, other loads, inner loops and sampled noise are independent choices. Remark 4.2 gives a frequency gain numerator of −20, correcting our earlier record. Sign tests are separate. Waveforms, switching controls and hardware remain unverified.

按图 7 接线，假设 DG4 在 3 至 3.5 s 同时断开电路和通信。G1 中 DG5 失去参考路径，G2 中 DG3 直接发送给 DG5。两个原图推导值为 1 和 0 个未钉扎模式。100 和 50 µs 电气步长均复算得 1 和 0，归档容差为 0。保留 DG4 通信中继时两图均为 0。

只核对通信图的条件推论。原试验拔机时的转发规则未确认。图 4 的阻抗、剩余负荷、内环与采样噪声采用独立设定。更正本地记录，注 4.2 的频率增益分子为 −20。符号试验单列，未验收原文波形、开关控制或硬件。

## Two structural checks

Fig. 7 on p. 8 of the accepted PDF supplies the directed edges. Section V-A on p. 7 supplies the timing. DG1 receives a reference. Both chains continue through DG2 and DG3 to DG4. DG5 receives from DG4 in G1, from DG3 in G2. The two archived targets are structural implications, conditional on DG4 also ceasing to relay. There is no digitized target here. The archive registration date is unknown.

| Case | Derived target | 100 µs | 50 µs | Absolute tolerance |
|---|---:|---:|---:|---:|
| G1, DG4 and links removed | 1 | 1 | 1 | 0 |
| G2, DG4 and links removed | 0 | 0 | 0 | 0 |

Read receiver enables from the recorded RX channels, pair them with the actual controller wiring and compute nullity of the receiving Laplacian with the DG1 pin. Remove DG4's own row and column when its communication stops. Check reference reachability independently by traversing the two directed forests. There is only one possible isolated survivor here. DG4 stays in the communication graph in the relay test. In that case both graphs retain a path to every surviving unit.

## Electrical test bed

The Fig. 4 circuit retains five converter filters, four line branches and four RL loads. Each balanced converter has two modulated stationary-axis legs on split ±650 V rails, a 1.2 mH choke, 80 µF capacitor and 1.8 mH output inductor. The power-invariant axes use a 380 V vector magnitude and 50 Hz. Initialize by solving the loaded droop power flow. Measure choke current, capacitor voltage and terminal current. A damped current controller with load feedforward and rotating-frame voltage PI drives the averaged bridge from these measurements. DG4 uses a 28 Ω path across its output inductor during interruption and a series terminal meter. The complete impedance assumptions are in protocol.json.

Secondary action starts at 1.5 s. The additional load at bus 1 is rated 19.4 kW and 13.3 kvar at 380 V and 50 Hz. It joins at 2 s, doubling the nominal load there. Another 0.1 of variance is applied to the base 0.1 at 2.5 s using the doubled variance. DG4 trips at 3 s and returns at 3.5 s. Each link uses reproducible, standardized uniform draws at the controller clock for the frequency, droop power and reduced voltage channels. These are separate finite-rate disturbances. The noisy cases double a 0.3 baseline instead. This implementation cannot identify continuous white-noise intensity from packet variance.

The frequency channel follows Eq. (1), using the measured filtered power in the droop relation. The two error terms in Eq. (23) combine into a nominal-frequency difference at each receiver. Only DG1 uses a frequency pin. Use the negative neighbor sign for the long trials. The voltage channel uses Eq. (5) as a reference model, the neighbor sign in Eq. (11) and a chosen local coefficient pair of −400 and −100. It starts from measured voltage. Tracking uses our own inner loops. This does not establish exact cancellation of the detailed generator dynamics in Eq. (17).

## Separate diagnostics

The quiet paired tests add 0.25 rad/s to DG5's nominal frequency at 3.1 s. Reconstruct the change relative to the matching unperturbed circuit from measured frequency and droop power. At 10 ms G1 retains 0.25 rad/s while G2 retains about 0.00175 rad/s. Electrical coupling can still affect actual frequency when communication is lost.

Remark 4.2 specifies −20/(1+t), correcting the −50 numerator in the earlier local record. On G2, DG4 and DG5 each receive a unit-weight link from DG3. Subtract their updates in Eq. (23) using Eq. (25) as the integrator. With Eq. (1) the local variable is x = ω + mP = ωₙ. DG3's common term cancels. Without noise the nominal-frequency difference Δ = x₄ − x₅ satisfies dΔ/dt = 2000 Δ/(1+t) with the printed signs. A zero-mean additive perturbation leaves this mean equation unchanged. The exact three-millisecond gain starting at 1.5 s is (2.503/2.5)^2000 = 11.0073. Reversing one sign gives 0.09085. The G2 positive and negative tests impose a 0.01 rad/s difference immediately before activation. With a 100 µs controller the measured gains are 10.0497 and 0.08209. With a 50 µs controller they are 10.5053 and 0.08648. They agree with the discrete product of Euler factors under electrical step refinement. These are separate diagnostics of the written update, independent of the two structural checks. Eq. (21) would add the derivative of mP when reconstructing ωₙ. Its interpretation and the authors' implemented signs remain open. No claim about the published waveforms follows.

The load, reference and controller sensitivity results come from an independent averaged implementation. No switching waveform, protected equipment or hardware outcome is accepted. Full-grid and half-grid runs keep the controller clock unchanged. Use python3 analyze_release.py for the independent graph and sign checks with NumPy. Use --replay with PHIL configured to reconstruct all measurements.

[Paper](https://doi.org/10.1109/tsg.2018.2834951) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
