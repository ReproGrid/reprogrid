"""Exact-delay ISGE current loop and independently solved block equations."""

import numpy as np


def blocks(s,cfg,emulator_hz,extra=0):
    t=cfg["table_i"]
    c=cfg["sections_iii_iv"]
    t1=1/t["cut_switch_hz"]
    t2=1/t["isge_switch_hz"]
    tf=c["current_filter_us"]*1e-6
    pmsm=t["ldq_h"]*s+t["stator_r_ohm"]
    physical=t["interface_l_h"]*s+t["interface_r_ohm"]
    g1=1/pmsm
    g3=1/physical
    g4=1/(1+tf*s)
    pic=2*np.pi*c["cut_design_bandwidth_hz"]*pmsm/s
    pie=2*np.pi*emulator_hz*physical/s
    delay=np.exp(-s*(1.5*t2+extra))
    forward=np.exp(-s*(t1+t2/2+extra))
    relative=np.exp(-s*((t1-t2)/2))
    return t1,t2,tf,g1,g3,g4,pic,pie,delay,forward,relative


def loops(s,cfg,emulator_hz,extra=0):
    t1,_,_,g1,g3,g4,pic,pie,delay,forward,relative=blocks(s,cfg,emulator_hz,extra)
    internal=pie*g3*g4*delay
    plant=g3*g4*(pie*g1+relative-1)*forward/(1+internal)
    machine=pic*g1*g4*np.exp(-1.5*s*t1)
    return pic*plant,machine,internal


def independently_solved(s,cfg,emulator_hz):
    _,_,_,g1,g3,g4,pic,pie,delay,forward,relative=blocks(s,cfg,emulator_hz)
    circuit=np.array([[1,-g3*g4], [pie*delay,1]],dtype=complex)
    drive=np.array([0,forward*(pie*g1+relative-1)])
    measured=np.linalg.solve(circuit,drive)[0]
    return pic*measured


def reduced_emulator(s,cfg,hz):
    _,t2,tf,_,g3,g4,_,pie,delay,*_=blocks(s,cfg,hz)
    exact=pie*g3*delay/(1+pie*g3*g4*delay)
    k=2*np.pi*hz
    time=1.5*t2+tf
    approximate=(k/time)/(s*s+s/time+k/time)
    return exact,approximate
