"""Compare a trapezoidal companion circuit and ngspice with an exact LCL step."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent


def exact(p):
    l1, l2, c = p["L1_H"], p["L2_plus_Lg_H"], p["C_F"]
    r1, r2 = p["R1_ohm"], p["R2_ohm"]
    a = np.array([[-r1/l1, -1/l1, 0], [1/c, 0, -1/c], [0, 1/l2, -r2/l2]])
    drive = np.array([p["source_step_V"]/l1, 0, 0])
    equilibrium = np.linalg.solve(-a, drive)
    poles, modes = np.linalg.eig(a)
    coefficients = np.linalg.solve(modes, -equilibrium)
    def voltage(times):
        return equilibrium[1] + (np.exp(times[:, None]*poles) @ (modes[1]*coefficients)).real
    return voltage, float(np.max(poles.imag)/(2*np.pi))


def companion(p, h):
    vs = p["source_step_V"]
    l1, l2, c = p["L1_H"], p["L2_plus_Lg_H"], p["C_F"]
    r1, r2 = p["R1_ohm"], p["R2_ohm"]
    g1, g2, gc = 1/(r1+2*l1/h), 1/(r2+2*l2/h), 2*c/h
    times = h*np.arange(1+round(p["stop_s"]/h))
    values = np.zeros_like(times)
    v = i1 = i2 = ic = 0.
    for k in range(1, times.size):
        hist1 = g1*((2*l1/h-r1)*i1 + vs-v)
        hist2 = g2*((2*l2/h-r2)*i2 + v)
        histc = -gc*v-ic
        v = (g1*vs + hist1-hist2-histc)/(g1+g2+gc)
        i1 = g1*(vs-v)+hist1
        i2 = g2*v+hist2
        ic = gc*v+histc
        values[k] = v
    return times, values


def spice(p, h, exe):
    net = f"""LCL zero-energy step
V1 src 0 {p['source_step_V']}
R1 src left {p['R1_ohm']}
L1 left cap {p['L1_H']} IC=0
C1 cap 0 {p['C_F']} IC=0
L2 cap right {p['L2_plus_Lg_H']} IC=0
R2 right 0 {p['R2_ohm']}
.options method=trap maxord=2
.control
set numdgt=15
tran {h} {p['stop_s']} 0 {h} uic
wrdata vc.dat v(cap)
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)
        (path/"case.cir").write_text(net)
        subprocess.run([exe, "-n", "-b", "case.cir"], cwd=path, check=True, capture_output=True)
        t, v = np.loadtxt(path/"vc.dat", unpack=True)
    assert np.all(np.diff(t) > 0) and np.isclose(t[-1], p["stop_s"], rtol=0., atol=1e-12)
    return t, v


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ngspice", default="ngspice")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    binary = shutil.which(args.ngspice)
    if not binary:
        parser.error("Set --ngspice to an installed ngspice executable.")
    version = subprocess.check_output([binary, "--version"], text=True)
    p = json.loads((HERE/"protocol.json").read_text())
    reference, frequency = exact(p)
    rows, fixed_errors = [], []
    for condition in p["checks"]:
        h = condition["step_s"]
        limit = condition["max_abs_cap_voltage_error_V"]
        for name, (t, v) in (("companion", companion(p, h)), ("ngspice", spice(p, h, binary))):
            error = float(np.max(np.abs(v-reference(t))))
            rows.append({"method": name, "step_or_step_ceiling_s": h, "samples": len(t),
                         "max_abs_cap_voltage_error_V": error, "limit_V": limit, "passed": error <= limit})
            if name == "companion":
                fixed_errors.append(error)
    ratio = fixed_errors[0]/fixed_errors[1]
    result = {"ngspice_version": re.search(r"ngspice-\d+", version, re.I).group(),
              "damped_mode_Hz": frequency, "rows": rows, "fixed_step_error_ratio": ratio,
              "passed": all(r["passed"] for r in rows) and ratio >= p["minimum_fixed_step_error_ratio"]}
    args.out.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    if not result["passed"]:
        raise SystemExit("Benchmark outside protocol tolerance")


if __name__ == "__main__":
    main()
