"""Recompute this paper's independent model and compare it with the packaged numerical results."""
import argparse
import json
from pathlib import Path
import numpy as np
from study import calculate

ROOT = Path(__file__).resolve().parents[1]

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def scalar(value):
    return value.item() if isinstance(value, np.generic) else value.tolist()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'replayed', help='Directory for new numerical outputs')
    args = parser.parse_args()
    if args.out.resolve() == (ROOT / 'results').resolve():
        parser.error('Use a separate output directory to preserve the recorded reference results.')
    config = load(ROOT / 'configs/protocol.json')
    reference_values = load(ROOT / 'configs/reference_values.json')
    metrics, traces = calculate(config, reference_values)
    args.out.mkdir(parents=True, exist_ok=True)
    metrics_path = args.out / 'metrics.json'
    metrics_path.write_text(json.dumps(metrics, indent=2, allow_nan=False, default=scalar) + '\n', encoding='utf-8')
    np.savez_compressed(args.out / 'numerical_traces.npz', **traces)
    if not metrics.get('checks') or not all(metrics['checks'].values()):
        raise SystemExit('One or more model checks did not pass.')
    if (ROOT / 'results/metrics.json').exists():
        if load(metrics_path) != load(ROOT / 'results/metrics.json'):
            raise SystemExit('Model metrics differ from the archived run.')
        with np.load(ROOT / 'results/numerical_traces.npz', allow_pickle=False) as baseline:
            if set(traces) != set(baseline.files) or any(not np.array_equal(arr, baseline[k], equal_nan=True) for k, arr in traces.items()):
                raise SystemExit('Numerical arrays differ from the archived run.')
    print(f'{len(metrics["checks"])} model checks passed. Wrote {len(traces)} numerical arrays.')
if __name__ == '__main__':
    main()
