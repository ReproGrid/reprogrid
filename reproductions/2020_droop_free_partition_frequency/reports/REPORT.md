# How much power can the local island's rated load absorb?

After the Fig. 4 electrical partition, a balanced steady-state budget constrains the G1/G2 island. The plotted G2 voltage and current put the local phase voltage below 116.9 V. At that voltage the Table I nominal impedance can absorb up to 564 W.

![The green curve gives three-phase power for a fixed 500 W load at 110 V. At the observed plateau the two inverters imply 855 W after listed copper losses, which would require 143.9 V at the load.](../figures/diagnostic.png)

The green curve gives three-phase power for a fixed 500 W load at 110 V. At the observed plateau the two inverters imply 855 W after listed copper losses, which would require 143.9 V at the load.

The source is the accepted manuscript, p. 7, Fig. 1 and Table I, and p. 9, Fig. 4(a,c,d). After the breaker opens at 50 s the G1/G2 island supplies the local impedance connected between G1's virtual impedance and its transformer T1. G2 reaches this node through T2, line Z1 and T1. The p.u. base follows from the stated 110 times the square root of three volts line-to-line RMS. The three-phase budget assumes a balanced fundamental-frequency steady state, generator output power readings, nominal transformer ratios, no unlisted loads or losses, and voltage/current bases at the same port. The last assumptions identify which missing information can affect this test.

Four independent 75–95 s plateau medians from Fig. 4 were rounded once for distribution. For the plotted 431.20 W, 65.75 var and 0.992885 pu at G2, the balanced current is 1.331 A. Both transformers carry this current. Their total series resistance is 0.9902 ohms, giving 5.26 W of three-phase copper loss. Sum G1 and G2 active powers and subtract this loss to obtain the active demand that must be accounted for. A fixed local impedance at fixed frequency obeys P = 500 (V / 110)^2. This model allows a reactive component.

For the voltage bound, the sum of magnitudes of both transformer impedances, Z1 and the virtual reactance is 5.75 ohms. Applying the triangle inequality between the G2 voltage port and the load covers either side of the G2 virtual impedance. The broad test combines the extremes independently, allowing 345–455 W for either generator, reactive-power magnitude up to 500 var and 0.94–1.02 pu at G2. These bounds admit as much as 14.11 W of copper loss and 124.73 V at the load. At least 675.89 W remains after listed losses while the nominal impedance can draw at most 642.89 W.

The original model gave 0.24891 kW for each of G1 and G2 versus 0.400 ± 0.055 kW, and 0.72549 kW for each of G3 and G4 versus 0.750 ± 0.055 kW. Its qualitative communication-failure switching check passed. The package preserves all these recorded gates. The new code reruns the independent post-partition power budget.

Even over the full plotted reactive-power and voltage axes and the original active-power tolerances, at least 33 W remains unexplained. The actual load setting, other losses and the measurement boundaries are unresolved. The two original G1/G2 checkpoints remain outside tolerance.

## 中文结果

图 4 电气分区后，按三相平衡稳态核对 G1/G2 岛。由 G2 电压与电流给出的本地相电压上界为 116.9 V，表 I 的额定阻抗在此电压下最多吸收 564 W。

绿色曲线给出 110 V 下额定 500 W 的固定阻抗负载功率。两台逆变器的平台功率扣除已列铜损后为 855 W；要由该负载全部吸收，相电压需达 143.9 V。

把无功与电压扩至整幅图的纵轴范围，并沿用冻结的有功容差，仍有至少 33 W 待解释。需核实当时的负载设定、未列损耗和功率测点；原 G1、G2 两项仍然超差。

[Active Power Sharing and Frequency Regulation in Droop-Free Control for Islanded Microgrids Under Electrical and Communication Failures](https://doi.org/10.1109/TIE.2019.2939959)
