"""Exact volt–second balance and ripple for the two printed conduction intervals."""
from fractions import Fraction as F
import json

def evaluate(d,n,vin,inductance,switching_hz):
    d,n,vin=map(F,(d,n,vin))
    peak=vin/(1-(1+n)*d)
    v1=(1-d)*peak
    v2=n*d*peak
    up=vin+v2+(n-1)*v1
    down=vin-v1
    assert d*up+(1-d)*down==0
    physical=up*d/(switching_hz*inductance)
    fall=-down*(1-d)/(switching_hz*inductance)
    printed=n*d*peak/(switching_hz*inductance)
    assert physical==fall==(1-d)*printed and printed>physical
    return {k:str(v) for k,v in dict(duty=d,turns_parameter=n,input_V=vin,V1=v1,V2=v2,
        off_output_V=peak,printed_eq12_V=v1-v2/n,rise_choke_V=up,fall_choke_V=down,
        rise_A=physical,fall_magnitude_A=fall,printed_eq19_A=printed,ratio=physical/printed,
        boundary_initial_A=0,boundary_peak_A=physical,returned_A=physical-fall).items()}

def main():
    L=F(12,10000);fs=30000
    design=evaluate(F(1,4),2,50,L,fs)
    checks=[evaluate(d,n,50,L,fs) for n in (2,3,4) for d in (F(1,20),F(1,10),F(3,20))]
    return dict(proof_protocol='a_source_choke_volt_seconds',table_I=design,checks=checks,
        inductance_for_printed_2p77_A_H=str(L*F(design['rise_A'])/F('2.77')),
        scope='The ideal CCM-limit trajectory starts with zero choke current, rises for D*T, and returns to zero at T. Equations (1),(4),(5),(9)–(11),(13) establish both interval voltages. Equation (7) omits the off-time factor and its use in (19) overstates ripple by 1/(1-D). These are statements about the two-interval derivation, including the zero-valley boundary. Hardware switching records, DCM after current extinction and other transfer functions are outside this proof.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
