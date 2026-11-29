"""Specialize the two printed current rows at a branch-exchange-invariant state."""
from fractions import Fraction as Q
import json

def result():
    L=Q(12,10000);R=Q(50);Vin=Q(100)
    rows=[]
    for rc in (Q(0),Q(1,1000),Q(1,100),Q(1,10)):
        for v in (Q(50),Q(100),Q(150)):
            # Mode (1,0,0), Vc1=Vc2=100 and the two output currents=0.
            # Equal input terms in H. The diagonal damping terms multiply zero.
            h=(Vin+100)/L
            g41=-R/(L*(rc+R));g52=Q(0)
            L1=h+g41*v;L2=h+g52*v
            assert L2-L1==R*v/(L*(rc+R))>0
            rows.append(dict(capacitor_ESR=str(rc),equal_output_state_V=str(v),printed_L1_A_s=str(L1),
                        printed_L2_A_s=str(L2),printed_derivative_gap_A_s=str(L2-L1)))
    return dict(proof_protocol='three_switch_branch_symmetry',source='arXiv author manuscript, Fig. 1 and Fig. 3(a), Eqs. (11)–(13).',case='Equal component values, equal capacitor states, equal output currents zero and Q1=Q2=0,Qx=1. Identical inputs in Eq. (13) even if C1 and C2 input labels are exchanged.',
      signed_coefficient=dict(row4_column1='-R/[L1 (rC4+R)]',row5_column2='0'),cases=rows,
      permutations='Exchanging B and C together with L1/L2, C4/C3, Q2/Q1 and C2/C1 leaves the electrical circuit and this state invariant. A physically symmetric branch must have equal derivatives. The two printed current rows give a nonzero difference for every positive common output voltage tested here.')
if __name__=='__main__':print(json.dumps(result(),indent=2))
