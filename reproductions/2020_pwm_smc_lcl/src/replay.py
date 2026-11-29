"""Replay the frozen comparison and examine the assumed PR cutoff."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

from model import lcl_loop_matrix, lcl_study

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    target = parser.parse_args().out
    target.mkdir(parents=True, exist_ok=True)
    protocol = json.loads((ROOT / "configs/protocol.json").read_text())
    p = protocol["frozen_inputs"]
    metrics, internal, sensitivity, _, arrays = lcl_study(protocol)
    comparisons = []
    for row in protocol["source_checks"]:
        predicted = np.asarray(metrics[row["id"]])
        delta = predicted - row["source"]
        comparisons.append({
            "id": row["id"], "source": row["source"], "locator": row["locator"],
            "model": predicted.tolist(), "difference": delta.tolist(), "atol": row["atol"],
            "within_tolerance": bool(np.all(np.abs(delta) <= row["atol"])),
            "basis": "tracking of supplied amplitude targets" if predicted.ndim else "paper scalar",
        })
    def radius(kp, cutoff):
        return float(np.max(np.abs(np.linalg.eigvals(lcl_loop_matrix(p, kp, cutoff=cutoff)))))

    critical_cutoff = brentq(lambda cutoff: radius(13.0, cutoff) - 1.0, 2.0, 30.0)
    internal["radius_at_paper_kp13_assumed_cutoff10"] = radius(13.0, 10.0)
    internal["cutoff_for_unit_radius_at_kp13_rad_s"] = critical_cutoff
    checks = {
        "finite_traces": all(np.isfinite(a).all().item() for a in arrays.values()),
        "monotonic_time": all(bool(np.all(np.diff(arrays[key][:, 0]) > 0))
                              for key in ("averaged", "switched", "samples", "observer")),
        "cutoff_root_residual_below_1e-10": abs(radius(13.0, critical_cutoff) - 1) < 1e-10,
    }
    report = {"doi": protocol["doi"], "comparisons": comparisons, "internal": internal,
              "checks": checks, "sensitivity": sensitivity}
    (target / "metrics.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    np.savez_compressed(target / "traces.npz", **arrays)
    if not all(checks.values()) or not all(row["within_tolerance"] for row in comparisons):
        raise SystemExit("One or more checks failed")


if __name__ == "__main__":
    main()
