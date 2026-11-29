"""Run this study's independent model and check the frozen paper comparisons."""
import argparse
import json
from pathlib import Path

import numpy as np

from model import study


def serial(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value))


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False,
                               default=serial) + "\n", encoding="utf-8")


def run(protocol, out):
    values, internal, sensitivity, inverse, traces = study(protocol)
    claims = []
    for check in protocol["source_checks"]:
        result = values[check["id"]]
        target, computed = (check["source"], result) if "source" in check else result
        status = "unresolved"
        if computed is not None:
            observed = np.asarray(computed)
            expected = np.asarray(target)
            if expected.shape != observed.shape or not np.all(np.isfinite(observed)):
                raise ValueError(check["id"] + ": invalid shape or nonfinite result")
            status = "within_tolerance" if np.all(np.abs(observed - expected) <= check["atol"]) else "outside_tolerance"
        claims.append({**check, "source": target, "computed": computed, "status": status})
    for name, arr in traces.items():
        if arr.ndim != 2 or arr.shape[1] != len(protocol["columns"][name]) or not np.all(np.isfinite(arr)):
            raise ValueError(name + ": invalid trace")
    if set(traces) != set(protocol["columns"]):
        raise ValueError("Trace names do not match the saved column definitions")
    out.mkdir(parents=True, exist_ok=True)
    write(out / "source_comparison.json", {"doi": protocol["doi"], "source_claims": claims})
    write(out / "model_diagnostics.json", {"internal": internal, "sensitivity": sensitivity, "inverse": inverse})
    np.savez_compressed(out / "traces.npz", **traces)
    return claims


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    root = Path(__file__).resolve().parents[1]
    parser.add_argument("--out", type=Path, default=root / "replay-output")
    args = parser.parse_args()
    p = json.loads((root / "configs/protocol.json").read_text(encoding="utf-8"))
    rows = run(p, args.out)
    print(f"{len(rows)} frozen comparison rows, {sum(r['status']=='within_tolerance' for r in rows)} within tolerance")
