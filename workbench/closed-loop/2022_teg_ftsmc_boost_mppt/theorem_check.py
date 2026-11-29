"""Check the printed current-derivative MPP assertion using exact rational arithmetic."""
from fractions import Fraction as F
import json
from pathlib import Path

def verify():
    record=json.loads((Path(__file__).parent/'proof.json').read_text())
    p,q,beta=record['example']['p'],record['example']['q'],F(record['example']['beta'])
    assert (p,q)==(5,3) and beta>0 and 1<F(p,q)<2
    cell_r=F(record['example']['single_internal_resistance_ohm'])
    cell_matched_voltage=F(record['example']['single_matched_voltage_V'])
    ns,nparallel=record['example']['series'],record['example']['parallel']
    emf=ns*2*cell_matched_voltage
    r=F(ns,nparallel)*cell_r
    impp=emf/(2*r)
    pmax=(emf-r*impp)*impp
    # For the real odd root, S=0 is equivalent to beta^q (E-2Ri)^q - (2R)^p = 0.
    def residual(i):
        return beta**q*(emf-2*r*i)**q-(2*r)**p
    rmax=residual(impp)
    assert emf-2*r*impp==0 and rmax==-(2*r)**p<0
    assert residual(F(0))>0
    # Isolate the unique surface zero. E-2Ri is strictly decreasing and cubing preserves order.
    lo,hi=F(0),impp
    for _ in range(80):
        middle=(lo+hi)/2
        if residual(middle)>0:lo=middle
        else:hi=middle
    assert 0<lo<=hi<impp and residual(lo)>=0>=residual(hi)
    def power(i):return i*(emf-r*i)
    assert pmax-power(hi)==r*(hi-impp)**2>0
    assert hi-lo < F(1,10**20)
    return dict(proof_protocol='teg_mpp_surface',array_emf_V=str(emf),array_resistance_ohm=str(r),
                beta=int(beta),p=p,q=q,mpp_current_A_exact=str(impp),maximum_power_W_exact=str(pmax),
                surface_zero_polynomial_at_mpp_exact=str(rmax),mpp_on_printed_surface=False,
                surface_zero_current_A=float((lo+hi)/2),surface_zero_current_interval_exact=[str(lo),str(hi)],
                maximum_power_W=float(pmax),surface_zero_power_W=float(power((lo+hi)/2)),
                minimum_proved_power_deficit_W=float(pmax-power(hi)))
if __name__=='__main__':print(json.dumps(verify(),indent=2))
