import numpy as np
from scipy.integrate import solve_ivp

from model import classify,operating,rhs,search


def calculate(cfg,source):
    p,c,a=cfg['table_I'],cfg['table_II'],cfg['assumptions']; u=source['source_readback']['proposed_v']
    rows=[]; certlist=[]; certificate_trace=None; phase_data=None
    for idx,half in enumerate(c['state_ranges_a_v']):
        cert,data=search(p,half,a)
        amp_i,amp_v=half
        ii,vv=np.meshgrid(np.linspace(-amp_i,amp_i,7),np.linspace(-amp_v,amp_v,7)); offsets=np.c_[ii.ravel(),vv.ravel()]
        low,high=50.,80.
        # Fixed horizon reachability is a numerical benchmark separate from the certified bound.
        quick={**a,'trajectory_step_s':5e-5,'trajectory_duration_s':0.12}
        for _ in range(10):
            mid=(low+high)/2
            states,_=classify(p,mid,offsets+operating(p,mid),quick)
            if np.all(states==1):
                high=mid
            else:
                low=mid
        rows.append([idx+1,c['published_source_v'][idx],cert['command_v'],high]); certlist.append(cert)
        if idx==0:
            certificate_trace=np.array(sort_unique(data))
            phase_data=cert,half
    cert,half=phase_data
    x=operating(p,u); d=a['actual_roa_grid_side']; f_i=np.linspace(-30,30,d); f_v=np.linspace(-35,33,d)
    aa,bb=np.meshgrid(x[0]+f_i,x[1]+f_v); pts=np.c_[aa.ravel(),bb.ravel()]
    labels,_=classify(p,u,pts,a)
    q=np.array(cert['p']); alpha=np.linspace(0,2*np.pi,601)
    boundary=(np.linalg.solve(np.linalg.cholesky(q).T,np.array([np.cos(alpha),np.sin(alpha)])).T*half)+x
    box=np.array([[-1,-1],[-1,1],[1,1],[1,-1],[-1,-1]])*half+x
    starts=[]; signals=[]
    for command in (u,c['published_nominal_numerical_borderline_v'],59):
        init=operating(p,command)-half
        _,values=classify(p,command,init[None,:],a,trace=True)
        signals.append(values[:,0]); starts.append(init)
    time=np.arange(len(signals[0]))*a['trajectory_step_s']
    sol=solve_ivp(lambda _,v:rhs(p,v,u).ravel(),[0,time[-1]],starts[0],t_eval=time,rtol=1e-10,atol=1e-11)
    trace_err=max(abs(sol.y[1]-signals[0]))
    z=(pts-x)/half; claimed=np.einsum('ij,jk,ik->i',z,q,z)<=1
    corner=box[:4]-x; cover=max(np.einsum('ij,jk,ik->i',corner/half,q,corner/half))
    actual=h_check=p['power_w']/(x[1]*(x[1]-cert['voltage_radius']))
    # The candidate ellipse is a certificate only at its solved command or another command meeting h_max.
    visual_is_certified=actual<=cert['h']
    if not visual_is_certified:
        boundary=boundary-x+operating(p,cert['command_v'])
    m={'certificate_cases':certlist,'size_and_voltage_cases':rows,'published_command_equilibrium_v':x[1],
       'ellipsoid_corner_quadratic_max':cover,'published_command_sector_h':actual,'published_command_meets_our_certificate':visual_is_certified,
       'sampled_grid_point_counts':[int(sum(labels==k)) for k in (-1,0,1)],'sampled_certificate_nonconvergence_count':int(sum((labels!=1)&claimed)),
       'numerical_step_crosscheck_v':trace_err,
       'checks':{'original_one_bus_load':p['power_w']==source['source_readback']['one_bus_cpl_w'],
                 'certificate_matrices_strictly_verified':all(y['normalized_endpoint_max_eig']<0 for y in certlist),
                 'rectangle_covered':cover<=1+1e-7,
                 'rk4_and_independent_solution_match':trace_err<1e-3,
                 'voltage_branch_and_source_equivalent':abs(x[1]-c['nominal_equilibrium_bound_v'])<.2}}
    return m,{'safe':pts[labels==1],'fail':pts[labels==-1],'ellipse':boundary,'box':box,'time':np.c_[time*1000,*signals],
              'study':np.array(rows),'search':certificate_trace}


def sort_unique(rows):
    return sorted({(x['h'],x['command_v']) for x in rows})
