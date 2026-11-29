import numpy as np

from model import harmonic_solution,interpolate,time_solution


def calculate(cfg,source):
    p,a=cfg['table_I_III'],cfg['assumptions']; nodes=a['orders']; per=1/(6*p['f_hz']); query=np.arange(401)*per/401
    t,x,err,rhs=harmonic_solution(cfg,1,31)
    numerical=time_solution(cfg,1,x[0],query); ref=interpolate(t,x,query,per)
    tf,xf,erf,_=harmonic_solution(cfg,1,31,frozen=True)
    fixed=interpolate(tf,xf,query,per)
    scale_data=[]; hcoef=[]
    for scale in a['test_disturbance_scaling']:
        tt,xx,r,_=harmonic_solution(cfg,scale,31)
        ff=np.fft.rfft(xx[:,6])/len(xx); hcoef.append(2*abs(ff[1:6]));
        scale_data.append({'scale':scale,'mean_dc_v':np.mean(xx[:,6]),'dc_ripple_pp_v':np.ptp(xx[:,6]),'periodic_residual':r})
    _,xlin,errlin,_=harmonic_solution(cfg,1,31,linearized=True)
    conv=[]
    for n in nodes:
        ts,y,_,_=harmonic_solution(cfg,1,n)
        y=interpolate(ts,y,query,per)
        conv.append([n,np.sqrt(np.mean((y[:,6]-ref[:,6])**2))])
    va,src,ig,vg=rhs(t,x,diagnostic=True)
    v=x[:,6]; ia=x[:,0]+1j*x[:,1]; real_act=va*v/p['vdc']; dc_current=(va*ia.conjugate()).real/p['vdc']
    power_error=max(abs((real_act*ia.conjugate()).real-v*dc_current))
    six_amp=2*abs(np.fft.rfft(x[:,6])[1])/len(x)
    vdiff=np.max(abs(ref[:,6]-numerical[:,6])); idiff=np.max(abs(ref[:,4:6]-numerical[:,4:6]));
    result={'nominal_dc_pp_v':np.ptp(x[:,6]),'top_6th_dc_voltage_peak_v':six_amp,'periodic_matrix_residual':err,
            'dc_and_current_td_max_error':[vdiff,idiff], 'dc_frozen_changes_grid_current_rms_a':np.sqrt(np.mean(np.sum((ref[:,4:6]-fixed[:,4:6])**2,axis=1))),
            'exact_power_balance_error_w':power_error,'fixed_fundamental_linearization_residual':errlin,
            'fixed_fundamental_linearization_peak_dc_voltage_error_v':max(abs(xlin[:,6]-x[:,6])),
            'source_validation_error_pu':source['source_readback'],'grid_harmonic_sweep':scale_data,
            'checks':{'published_dc_and_periodic_current_model':err<1e-4 and erf<1e-4 and errlin<1e-4,
                      'nonlinear_harmonic_time_models_agree':vdiff<.05 and idiff<.05,
                      'exact_instantaneous_power_balance':power_error<1e-8,
                      'dc_link_coupling_recovered':six_amp>.1,
                      'spectral_truncation_reduces_error':conv[-1][1]<conv[0][1]}}
    return result,{'wave':np.c_[query*1000,ref[:,6],numerical[:,6],fixed[:,6],ref[:,4],numerical[:,4],fixed[:,4]],
                   'harmonic':np.c_[np.arange(1,6)*6,hcoef[1],hcoef[0],hcoef[2]],'conv':np.array(conv)}
