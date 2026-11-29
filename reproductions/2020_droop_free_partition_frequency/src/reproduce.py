"""Test the published local-load rating against the isolated G1/G2 power balance."""
import cmath
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
conditions = json.loads((ROOT / "inputs/conditions.json").read_text())
frozen = json.loads((ROOT / "inputs/frozen.json").read_text())
base = conditions["nominal_phase_voltage_V"]
rated_power = conditions["nominal_local_three_phase_power_W"]


def impedance(rating):
    magnitude, angle_deg = rating
    return cmath.rect(magnitude, math.radians(angle_deg))


transformer = impedance(conditions["transformer_ohm"])
line = impedance(conditions["line_ohm"])
virtual = impedance(conditions["virtual_ohm"])
resistance = (2 * transformer + line).real
# Sum of magnitudes deliberately covers either end of the G2 virtual reactance.
voltage_drop_coefficient = 2 * abs(transformer) + abs(line) + abs(virtual)


def balanced_current(active_W, reactive_var, voltage_V):
    return math.hypot(active_W, reactive_var) / (3 * voltage_V)


def copper_loss(current_A):
    return 3 * resistance * current_A ** 2


def nominal_power(voltage_V):
    return rated_power * (voltage_V / base) ** 2


def required_voltage(load_W):
    return base * math.sqrt(load_W / rated_power)


sample = conditions["readout"]
voltage = base * sample["V2_pu"]
current = balanced_current(sample["P2_W"], sample["Q2_var"], voltage)
demand = sample["P1_W"] + sample["P2_W"] - copper_loss(current)
delta = voltage_drop_coefficient * current
central = {
    "current_A": current,
    "listed_copper_loss_W": copper_loss(current),
    "remaining_active_demand_W": demand,
    "required_voltage_for_nominal_load_V": required_voltage(demand),
    "possible_voltage_interval_V": [voltage - delta, voltage + delta],
    "nominal_load_max_W": nominal_power(voltage + delta),
    "residual_above_nominal_model_W": demand - nominal_power(voltage + delta),
}

frame = conditions["conservative_frame"]
pmin, pmax = frame["each_generator_P_interval_W"]
vlo, vhi = np.array(frame["V2_interval_pu"]) * base
imax = balanced_current(pmax, frame["abs_Q2_limit_var"], vlo)
vmax = vhi + voltage_drop_coefficient * imax
pminimum = 2 * pmin - copper_loss(imax)
wide = {
    "max_current_A": imax,
    "max_listed_copper_loss_W": copper_loss(imax),
    "min_remaining_active_demand_W": pminimum,
    "min_required_voltage_V": required_voltage(pminimum),
    "max_possible_voltage_V": vmax,
    "max_fixed_nominal_load_W": nominal_power(vmax),
    "lower_bound_unexplained_power_W": pminimum - nominal_power(vmax),
}
assert resistance > 0 and wide["lower_bound_unexplained_power_W"] > 0
result = {"frozen_prior_checks_unchanged": frozen, "figure4_readout": sample,
          "reported_series_real_ohm": resistance,
          "conservative_voltage_drop_bound_ohm": voltage_drop_coefficient,
          "observed_plateau": central, "whole_frame_bounds": wide}
(ROOT / "results/diagnostic.json").write_text(json.dumps(result, indent=2) + "\n")

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.labelcolor": "#233943", "text.color": "#233943"})
fig, axes = plt.subplots(1, 2, figsize=(11.4, 5.1), gridspec_kw={"width_ratios": [1.26, 1]})
fig.subplots_adjust(left=.085, right=.97, bottom=.16, top=.77, wspace=.36)
fig.suptitle("The local island draws more than the nominal load accounts for", x=.085, y=.94,
             ha="left", fontsize=17, weight="bold")
fig.text(.085, .855, "Electrical partition at 50 s   ·   G1 and G2 supply one local impedance   ·   Three-phase power",
         color="#52707a", fontsize=10)
teal, orange, dark = "#147979", "#b65a31", "#284d65"
ax = axes[0]
domain = np.linspace(96, 153, 300)
ax.plot(domain, nominal_power(domain)/1000, lw=2.8, color=teal,
        label="500 W load at 110 V")
ax.axvspan(*central["possible_voltage_interval_V"], color=teal, alpha=.13,
           label="Voltage bound from Fig. 4 plateau")
ax.axhline(demand / 1000, color=orange, ls="--", lw=1.5)
ax.plot(central["required_voltage_for_nominal_load_V"], demand/1000, "o", color=orange, markersize=6)
ax.annotate(f"Required {required_voltage(demand):.1f} V", (required_voltage(demand), demand/1000), xytext=(-10,10),
            textcoords="offset points", ha="right", color=orange, weight="bold", fontsize=9.5)
ax.set(xlabel="Local phase voltage (V RMS)", ylabel="Active power (kW)", xlim=(96,153), ylim=(.35,1.01))
ax.set_title("Voltage needed by the rated impedance", loc="left", fontsize=11.5, weight="bold", pad=9)
ax.legend(loc="upper left", frameon=False, fontsize=8)
ax.grid(axis="y", alpha=.2)
ax = axes[1]
groups = [("Read plateau", central["nominal_load_max_W"], demand),
          ("Full axis bounds", wide["max_fixed_nominal_load_W"], pminimum)]
for pos, (label, permitted, required) in enumerate(groups):
    ax.plot([permitted, required], [pos, pos], lw=4, color="#d4dfe1", zorder=2)
    ax.scatter(permitted, pos, s=65, c=teal, zorder=3)
    ax.scatter(required, pos, s=65, c=orange, zorder=3)
    ax.text(permitted, pos-.11, f"≤{permitted:.0f} W", ha="center", va="top", color=teal, weight="bold")
    ax.text(required, pos+.11, f"{'≥' if pos else ''}{required:.0f} W", ha="center", va="bottom", color=orange, weight="bold")
ax.set(yticks=[0,1], yticklabels=[g[0] for g in groups], ylim=(1.45,-.5), xlim=(520,900),
       xlabel="Three-phase active power (W)")
ax.set_title("Load ceiling and required demand", loc="left", fontsize=11.5, weight="bold", pad=9)
ax.tick_params(axis="y", length=0, labelsize=9)
ax.grid(axis="x", alpha=.2)
fig.savefig(ROOT / "figures/diagnostic.png", dpi=160, facecolor="white")
