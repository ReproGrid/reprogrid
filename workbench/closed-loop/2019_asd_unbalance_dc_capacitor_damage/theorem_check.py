"""Check the constant-stress inverse in the public author manuscript using exact fractions."""
from fractions import Fraction as F
from pathlib import Path
import json
import sys


def ln2_interval(terms=28):
    # ln 2 = 2 atanh(1/3), with positive terms and a geometric upper tail.
    x = F(1,3)
    lower = 2*sum(x**(2*n+1)/(2*n+1) for n in range(terms))
    upper = lower+2*x**(2*terms+1)/((2*terms+1)*(1-x*x))
    return lower,upper


def proof():
    voltage_ratio=F(1); p1=4; p2=10; T0=105; L0=5000; hours=500; q=2
    rows=[]
    for T in [85,95]:
        exponent=F(T0-T,p2)
        assert exponent.denominator==1
        life=L0*voltage_ratio**(-p1)*2**exponent.numerator
        damage=F(hours,life)**q
        argument=damage*voltage_ratio**(-p1)/L0
        assert 0<argument<1 and T<T0
        rows.append(dict(hotspot_C=T,lifetime_h=str(life),duration_h=hours,damage=str(damage),
                         printed_log_argument=str(argument),printed_temperature_greater_than_T0=True))
    # Increasing true temperature at fixed duration quadruples the ratio of
    # dimensionless log arguments. All common positive normalization factors cancel.
    ratio=F(rows[1]['printed_log_argument'])/F(rows[0]['printed_log_argument'])
    assert ratio==4 and rows[1]['hotspot_C']-rows[0]['hotspot_C']==10
    lower,upper=ln2_interval()
    print_delta=(-2*p2*upper,-2*p2*lower)
    assert F('-13.863')<print_delta[0]<print_delta[1]<F('-13.862')
    # Holding temperature fixed and changing only duration must not change its inverse.
    assert (F(2*hours,20000)**q)/F(rows[0]['damage'])==4
    return dict(proof_protocol='capacitor_damage_temperature_inverse',doi='10.1109/TPEL.2018.2863701',
                source_version='Aalborg University public author manuscript, PDF pp. 4–7',
                source_equations={'lifetime':'Eq. (4), PDF p. 5','damage':'Eqs. (6)–(7), PDF pp. 6–7',
                                  'claimed_inverse':'Eq. (10) and Fig. 4, PDF p. 7'},
                example=dict(electrolytic_L0_h=L0,T0_C=T0,V0_V=450,applied_V=450,p1=p1,p2_C=p2,
                             damage_exponent=q,stress_duration_h=hours,rows=rows),
                exact_comparison=dict(true_warm_minus_cold_C=10,ratio_of_printed_log_arguments='4',
                                      printed_warm_minus_cold_C='-10 ln(4)',strict_bounds_C=['-13.863','-13.862'],
                                      log2_natural_interval=[str(lower),str(upper)]),
                constant_temperature_duration_test=dict(temperature_C=85,durations_h=[500,1000],
                                                       printed_difference_C='-10 ln(4)',true_difference_C=0),
                inverse_for_fixed_q_and_duration='T0-p2*log2((t/(D^(1/q)*L0))*(V/V0)^p1)',
                method_verified=True,registered_pass=False,full_paper=False,misconduct_inference=False)


if __name__=='__main__':
    data=proof()
    if sys.argv[1:]==['--check']:
        assert data==json.loads(Path(__file__).with_name('proof.json').read_text())
        print('Verified opposite temperature changes for the fixed-duration profiles and the constant-temperature test.')
    else:
        print(json.dumps(data,ensure_ascii=False,indent=2))
