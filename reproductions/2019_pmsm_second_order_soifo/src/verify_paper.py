"""Check the four registered Fig. 5 magnitude comparisons against a reader-supplied PDF."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from read_figures import SHA, extract
from study import calculate

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf',type=Path)
    parser.add_argument('--metrics',type=Path)
    args=parser.parse_args()
    if sha256(args.pdf.read_bytes()).hexdigest()!=SHA:
        parser.error('The PDF differs from the revision used to calibrate the paper figures.')
    base=Path(__file__).resolve().parents[1]
    cfg=json.loads((base/'configs/protocol.json').read_text())
    metrics,_=calculate(cfg,extract(args.pdf))
    if args.metrics: args.metrics.write_text(json.dumps(metrics,indent=2,allow_nan=False)+'\n')
    for method,row in metrics['fig5'].items():
        err=row['rmse_with_pdf_gain_convention_db']
        print(f'{method}: {err:.6f} dB RMS; acceptance tolerance 0.15 dB')
        if err>0.15: raise SystemExit(1)
if __name__=='__main__':main()
