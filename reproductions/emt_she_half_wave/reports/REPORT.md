# A Universal Formulation for Multilevel Selective-Harmonic-Eliminated PWM With Half-Wave Symmetry

[Paper](https://doi.org/10.1109/tpel.2018.2819724)

Independent numerical study of Harmonics (% fundamental). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖九电平半波对称 SHE。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| third_harmonic_pct | Table II, Case II-HW, PDF p.11 | [51.9, 11.82, 9.52] | [51.899944, 11.815674, 9.5168662] | 0.2 | reported output or trend at the listed conditions |
| ninth_harmonic_pct | Table II, Case II-HW, PDF p.11 | [18.69, 10.86, 2.59] | [18.687593, 10.85488, 2.5939784] | 0.2 | reported output or trend at the listed conditions |
| line_voltage_THD_pct | Table II, Case II-HW, PDF p.11 | [15.64, 7.47, 7.4] | [15.587046, 7.4372067, 7.3774779] | 0.4 | reported output or trend at the listed conditions |
| eliminated_harmonic_max_pct | Table III and Section V, PDF p.15 | [0, 0, 0] | [0.024000623, 0.013398564, 0.011208567] | 0.09 | reported output or trend at the listed conditions |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- The printed angles have four decimal places. Use their literal time sequence and positive/negative jumps.
- Table II phase triplen amplitudes are directional and the line spectrum cancels triplen. 50 Hz, 1 V cells and 1 ohm Y resistors give a per-unit switching fixture.
- THD cutoff is not marked in Table II; use 2000 harmonics as baseline and report 49/99/199/999 separately. The paper's angle search is not repeated because the published solution set is the native gate input.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 3 saved arrays (3000 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

通过原表角度验证开关序列和谐波。直流单元用 1 V 归一化，遗传算法搜索和实验损耗留在研究范围外。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Harmonic orders 3–37 for three modulation indices, with the paper and simulated line voltage THD.](../figures/model_response.png)

三个调制比下的 3–37 次谐波，以及复算线电压总谐波畸变率与论文表 II 的对照。
