"""Audit Table IV against multiple voltage bases and its printed rounding."""
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys
import pymupdf

def check(pdf):
    with pymupdf.open(pdf) as document:
        page=document[7]
        words=page.get_text('words')
    rows=[]
    for k in range(5):
        y=98.097+k*13.4535
        entries=sorted((w for w in words if abs(w[1]-y)<1 and w[0]>310),key=lambda w:w[0])
        values=[w[4] for w in entries]
        assert len(values)==10 and int(values[0])==k+1
        for p in range(3):
            a,b=int(values[1+p]),int(values[4+p]);v=Q(values[7+p])
            rows.append(dict(bus=k+1,phase='ABC'[p],full_V=a,reduced_V=b,difference_V=abs(a-b),printed_percent=str(v),
                percent_of_full=float(100*Q(abs(a-b),a)),percent_of_nominal=100*abs(a-b)/(12470/(3**.5)),
                percent_of_reduced=float(100*Q(abs(a-b),b))))
    special=next(row for row in rows if row['bus']==4 and row['phase']=='B')
    assert [special[k] for k in ('full_V','reduced_V','printed_percent')]==[7681,7614,'11/200']
    low,high=Q(100*66,7682),Q(100*68,7613)
    assert low>Q(75,1000)
    return dict(proof_protocol='feeder_table_iv_voltage_error',primary_sha256=sha256(pdf.read_bytes()).hexdigest(),
       table_IV=rows,bus4_B=special,rounding_interval_percent_of_either_voltage=[float(low),float(high)],
       tolerance_percentage_points=.02,registered_printed_value_percent=.055,within_band=False,
       implied_difference_V_at_nominal=.00055*12470/(3**.5),
       finding='Reading the full and reduced phase-B voltages as printed, the difference is 67 V. Neither full/reduced voltage nor the nominal phase-voltage base gives 0.055 percent. The underlying utility data would be needed to determine which entry to change.')
if __name__=='__main__':print(json.dumps(check(Path(sys.argv[1])),indent=2))
