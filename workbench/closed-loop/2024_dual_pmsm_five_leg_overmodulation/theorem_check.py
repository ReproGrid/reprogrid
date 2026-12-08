"""Exact adjacent-vector geometry for the published 64 V bridge."""

from fractions import Fraction
import json


def check():
    dc=Fraction(64)
    command=Fraction(20)
    # At the sector I midpoint sin(π/6) is exactly 1/2.
    printed_dwell=(command/2)/(dc/2)
    active_ray=2*dc/3
    sum_sq=2*(active_ray*printed_dwell)**2*(1+Fraction(1,2))
    exact_dwell_sq=command**2/(3*active_ray**2)
    assert 2*printed_dwell<1 and 4*exact_dwell_sq<1
    assert sum_sq/command**2==Fraction(4,3)
    return dict(proof_protocol='five_leg_eq9_volt_seconds',dc_bus_V=str(dc),period_us=200,
                selected_command_V=str(command),printed_dwell_fraction=str(printed_dwell),
                corrected_each_dwell_fraction_squared=str(exact_dwell_sq),
                printed_result_magnitude_squared=str(sum_sq),printed_to_command_squared=str(sum_sq/command**2))


if __name__=='__main__':
    print(json.dumps(check(),indent=2))
