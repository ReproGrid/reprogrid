# EMT event handling in a physically isolated RLC branch

The reference paper places a freely oscillating RLC branch next to a PWM half-bridge. ReproGrid reconstructs each branch and examines the effect of sharing event times or changing integration method at switch events. [Report](reports/REPORT.md) · [Original article](https://doi.org/10.1109/TPWRD.2018.2797259)

按图 7 同时建立开关半桥与独立 RLC 支路，对比 1.5 kHz 与 15 kHz 两种开关频率下的数值误差。使用 Python 3.12 在本目录运行。

```sh
python -m pip install -r requirements.txt
python src/replay.py
```
