"""Regenerate the frequency and duration diagnostics for Experiment 1."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import max_len_seq

ROOT = Path(__file__).resolve().parents[1]
CHIP_RATE = 5000
SAMPLE_RATE = 20000
PERIODS = 5


def measure(bits, chip_rate):
    chips = 2.0 * max_len_seq(bits)[0] - 1.0
    samples_per_chip = SAMPLE_RATE // chip_rate
    assert samples_per_chip * chip_rate == SAMPLE_RATE
    samples = np.repeat(chips, samples_per_chip)
    spectrum = np.abs(np.fft.rfft(samples)) / len(samples)
    freqs = np.fft.rfftfreq(len(samples), 1 / SAMPLE_RATE)
    lines = freqs[1:len(chips)//2+1]
    assert np.min(spectrum[1:len(lines)+1]) > 1e-3
    duration = PERIODS * len(samples) / SAMPLE_RATE
    return freqs, spectrum, {
        "bits": bits, "chips": len(chips), "chip_rate_hz": chip_rate,
        "samples_per_chip": samples_per_chip, "duration_s": duration,
        "adjacent_line_spacing_hz": float(np.median(np.diff(lines))),
        "second_line_hz": float(lines[1]), "five_period_fft_grid_hz": 1 / duration,
        "paper_spacing_hz": 4.9, "spacing_tolerance_hz": .1,
        "paper_duration_s": 2.0, "duration_tolerance_s": .1,
        "spacing_within": bool(abs(lines[0]-4.9) <= .1),
        "duration_within": abs(duration-2.0) <= .1,
    }


def run():
    f, a, nominal = measure(11, CHIP_RATE)
    cases = [nominal, measure(10, CHIP_RATE)[2], measure(11, 10000)[2]]
    assert not nominal["spacing_within"] and nominal["duration_within"]
    assert all(c["spacing_within"] and not c["duration_within"] for c in cases[1:])
    # Check the sparse spectrum of the complete, uniformly sampled five-period record.
    sequence = np.repeat(2.0 * max_len_seq(11)[0] - 1, 4)
    repeated = np.abs(np.fft.rfft(np.tile(sequence, PERIODS)))
    assert repeated[1:100][np.arange(1,100)%PERIODS != 0].max() / repeated[5] < 1e-11
    results = {"cases": cases, "sample_rate_hz": SAMPLE_RATE, "periods": PERIODS,
               "first_ten_lines_hz": f[1:11].tolist(), "raw_acquisition_available": False}
    (ROOT/"results/diagnostic.json").write_text(json.dumps(results, indent=2)+"\n")
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.2,4.35), constrained_layout=True)
    freqs = np.fft.rfftfreq(len(sequence)*PERIODS, 1/SAMPLE_RATE)
    sel = freqs <= 28
    relative = repeated[sel] / repeated[PERIODS]
    ax.vlines(freqs[sel], 0, relative, color="#137477", lw=2)
    ax.scatter(freqs[sel], relative, color="#137477", s=13)
    ax.axvspan(4.8,5.0,color="#d67f33",alpha=.47)
    ax.annotate("second line", (f[2], .99), (8,.72), arrowprops={"arrowstyle":"->","color":"#b46226"})
    ax.set(xlabel="Frequency (Hz)",ylabel="Amplitude / first excited line",title="Excited lines in a five-period record",ylim=(-.04,1.18))
    clock = np.linspace(3300,12000,420)
    for bits,col in [(10,"#9b5b20"),(11,"#137477")]:
        duration=PERIODS*(2**bits-1)/clock
        bx.plot(clock/1000,duration,color=col,lw=2.5,label=f"{bits}-bit sequence")
    bx.axhspan(1.9,2.1,color="#94afc1",alpha=.3,label="reported duration ± tolerance")
    bx.scatter([5,5,10],[c["duration_s"] for c in cases],color="#293b4a",zorder=4)
    bx.set(xlabel="Chip clock (kHz)",ylabel="Duration of five periods (s)",title="Timing separates two alternative settings")
    bx.legend(frameon=False,fontsize=8)
    for panel in (ax,bx):
        panel.spines[["right","top"]].set_visible(False)
        panel.grid(axis="y",alpha=.18)
    fig.savefig(ROOT/"figures/diagnostic.png", dpi=175, facecolor="white")
    plt.close(fig)

if __name__ == "__main__":
    run()
