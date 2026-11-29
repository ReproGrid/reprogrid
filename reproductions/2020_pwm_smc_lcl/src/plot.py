"""Plot the simulated A-phase current and the sampled-loop stability boundary."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import TwoSlopeNorm, LinearSegmentedColormap
import numpy as np

from model import lcl_loop_matrix

ROOT = Path(__file__).resolve().parents[1]


def stability_surface(p):
    gains = np.linspace(8., 16., 161)
    cutoffs = np.linspace(2., 30., 113)
    radii = np.empty((cutoffs.size, gains.size))
    for row, cutoff in enumerate(cutoffs):
        for col, gain in enumerate(gains):
            if col == 0:
                matrix = lcl_loop_matrix(p, gain, cutoff=cutoff)
            # The only proportional gain entry is feedback from grid current.
            matrix[-1, 2] = -gain
            radii[row, col] = max(abs(np.linalg.eigvals(matrix)))
    return gains, cutoffs, radii


def draw(target, lang, p, traces, metrics, field):
    zh = lang == "zh"
    def tr(english, chinese):
        return chinese if zh else english
    if zh:
        options = ("Noto Sans CJK SC", "Hiragino Sans GB", "Microsoft YaHei", "SimHei", "Arial Unicode MS")
        installed = set(font_manager.get_font_names())
        font = next((name for name in options if name in installed), None)
        if font is None:
            raise RuntimeError("Install a CJK font such as Noto Sans CJK SC for the Chinese figure.")
    else:
        font = "DejaVu Sans"
    plt.rcParams.update({"font.family": font, "axes.unicode_minus": False, "font.size": 10,
                         "axes.labelcolor": "#253e4b", "text.color": "#162f3e",
                         "xtick.color": "#415660", "ytick.color": "#415660"})
    fig = plt.figure(figsize=(10, 7.3), facecolor="white", layout="constrained")
    gs = fig.add_gridspec(2, 2, height_ratios=(1, 1.15))
    wave = fig.add_subplot(gs[0, :])
    zoom = fig.add_subplot(gs[1, 0])
    plane = fig.add_subplot(gs[1, 1])
    wave.set_title(tr("Grid current across the amplitude step", "电流指令减半前后的网侧电流"), loc="left", weight="bold", pad=10)
    zoom.set_title(tr("Current near the step", "切换时刻附近的电流"), loc="left", weight="bold", pad=10)
    plane.set_title(tr("Stability of the sampled loop", "采样闭环的稳定边界"), loc="left", weight="bold", pad=10)
    fig.suptitle(tr("Three-phase LCL inverter", "三相 LCL 并网逆变器"), fontsize=21, weight="bold", x=0.02, ha="left")
    ts = traces["samples"][:, 0]
    grid = traces["samples"][:, 3]
    at = p["time_start_step_s"]
    target_amps = p["current_peak_A"]
    ref = np.where(ts < at, *target_amps) * np.sin(2 * np.pi * p["grid_f_Hz"] * ts)
    for ax, limits in ((wave, (60, 160)), (zoom, (97.5, 105.5))):
        ax.plot(1000*ts, grid, color="#007b80", lw=1.8, label=tr("Switched model", "开关模型"))
        ax.plot(1000*ts, ref, color="#a24622", lw=1, ls="--", label=tr("Command", "给定电流"))
        ax.axvline(1000*at, color="#61747a", lw=.8, ls=":")
        ax.set(xlim=limits, xlabel=tr("Time (ms)", "时间 (ms)"), ylabel=tr("A-phase current (A)", "A 相电流 (A)"))
        ax.grid(color="#dae2e5", lw=.6)
        ax.spines[["top","right"]].set_visible(False)
        if ax is zoom:
            shown = (ts*1000>=limits[0]) & (ts*1000<=limits[1])
            ax.set_ylim(min(grid[shown].min(), ref[shown].min())-1, max(grid[shown].max(), ref[shown].max())+1)
    wave.legend(ncols=2, loc="upper right", frameon=True, facecolor="white")
    kp, cutoff, rho = field
    palette = LinearSegmentedColormap.from_list("stability", ["#19767c", "#e8f3f2", "#f4e4cb", "#a5412a"])
    image = plane.pcolormesh(kp, cutoff, rho, shading="auto", cmap=palette,
                             norm=TwoSlopeNorm(1, vmin=.98, vmax=1.08), rasterized=True)
    plane.contour(kp, cutoff, rho, levels=[1.], colors=["#153242"], linewidths=1.8)
    point = metrics["internal"]["cutoff_for_unit_radius_at_kp13_rad_s"]
    plane.scatter([10],[10], s=44, color="white", edgecolors="#153242", zorder=5)
    plane.scatter([13],[point], s=55, marker="D", color="#f8bc56", edgecolors="#153242", zorder=5)
    plane.annotate(tr("Nominal", "额定设定"), (10,10), xytext=(4,-15), textcoords="offset points")
    plane.annotate("17.50 rad/s", (13,point), xytext=(-8,9), ha="right", textcoords="offset points")
    plane.set(xlabel=tr("Proportional gain  $k_p$", "比例增益  $k_p$"), ylabel=tr("PR cutoff (rad/s)", "PR 截止角频率 (rad/s)"))
    bar = fig.colorbar(image, ax=plane, shrink=.92, pad=.025, extend="both")
    bar.set_label(tr("Pole radius", "极点模"))
    bar.set_ticks([.98,1,1.04,1.08])
    fig.savefig(target/f"lcl_step_{lang}.png", dpi=165, metadata={"Software":"ReproGrid"})
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=ROOT/"results")
    parser.add_argument("--out", type=Path, default=ROOT/"figures")
    parser.add_argument("--lang", choices=["en","zh","both"], default="en")
    args = parser.parse_args()
    params = json.loads((ROOT/"configs/protocol.json").read_text())["frozen_inputs"]
    metrics = json.loads((args.results/"metrics.json").read_text())
    field = stability_surface(params)
    args.out.mkdir(parents=True, exist_ok=True)
    with np.load(args.results/"traces.npz", allow_pickle=False) as traces:
        for lang in (["en","zh"] if args.lang == "both" else [args.lang]):
            draw(args.out, lang, params, traces, metrics, field)


if __name__ == "__main__":
    main()
