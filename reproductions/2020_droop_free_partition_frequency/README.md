# How much power can the local island's rated load absorb?

After the Fig. 4 electrical partition, a balanced steady-state budget constrains the G1/G2 island. The plotted G2 voltage and current put the local phase voltage below 116.9 V. At that voltage the Table I nominal impedance can absorb up to 564 W.

Use Python 3.12 and install the dependencies, then run

```sh
python -m pip install -r requirements.txt
python src/reproduce.py
```

The program regenerates `results/diagnostic.json` and `figures/diagnostic.png`. Original comparison values and tolerances are preserved in `inputs/frozen.json`. See the [full report](reports/REPORT.md) for the numerical method and remaining evidence gaps.

图 4 电气分区后，按三相平衡稳态核对 G1/G2 岛。由 G2 电压与电流给出的本地相电压上界为 116.9 V，表 I 的额定阻抗在此电压下最多吸收 564 W。

[Active Power Sharing and Frequency Regulation in Droop-Free Control for Islanded Microgrids Under Electrical and Communication Failures](https://doi.org/10.1109/TIE.2019.2939959)
