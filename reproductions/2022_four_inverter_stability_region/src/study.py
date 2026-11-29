import numpy as np
from scipy.optimize import linear_sum_assignment

from model import branches,constants,full,modal_roots,threshold


def calculate(cfg,source):
    p,a,t=cfg['author_case'],cfg['assumptions'],cfg['theorem_sweep']; rho=p['nominal_rho']; k=p['nominal_k']; m=p['nominal_m']; w,tau,_=constants(p)
    b,z=branches(p,rho)
    l=b@np.diag(1/z.imag)@b.T
    mu=np.linalg.eigvalsh(m*l)
    subset=np.r_[0,-1/tau,-1/tau,*[modal_roots(p,k,rho,x) for x in mu[1:]]].astype(complex)
    truth=full(p,m,rho,k)
    costs=abs(subset[:,None]-truth[None,:]); ii,jj=linear_sum_assignment(costs)
    eq_match=float(max(costs[ii,jj])); worst=threshold(p,t['as_published_k_worst'],t['as_published_rho_worst'])
    sweep=[]
    for r in np.linspace(*t['rho'],87):
        sweep.append([r,*[threshold(p,k,r) for k in (.3,1,5)]])
    droop=[]
    for scale in np.linspace(.2,3.0,140):
        row=[scale]
        for r in (rho,[.4,1.3,2.5]):
            poles=full(p,m*scale,r,k)
            row.append(max(q.real for q in poles if abs(q)>1e-8))
        droop.append(row)
    rand=np.random.default_rng(a['load_sample_seed']); eigen_cloud=[]; avg_shift=[]
    predicted_modes=subset[(subset.imag>1e-6)&(abs(subset)<500)]
    for _ in range(a['number_of_load_variations']):
        case=rand.uniform(*p['ranges_z_load_pu'],size=4)
        samples=full(p,m,rho,k,case); eigen_cloud.extend(samples[samples.imag>=-1e-10])
        avg_shift.append([min(abs(z-samples)) for z in predicted_modes])
    cloud=np.asarray(eigen_cloud)
    result={'laplacian_modes_mu':mu.tolist(),'independent_descriptor_vs_polynomial_max_residual':eq_match,
            'critical_mu_1p3_0p3':worst,'source_critical_mu':source['source_readback']['source_worst_mu_critical'],
            'loaded_modes_max_shift_per_no_load_mode':np.max(avg_shift,axis=0).tolist(),
            'checks':{'source_mu_spectrum_matches_labels':max(abs(mu[1:]-source['source_readback']['fig2_modes_mu_approx']))<.025,
                      'independent_full_descriptor_matches_18_eigenvalues':len(subset)==len(truth)==18 and eq_match<1e-7,
                      'original_critical_mu_value':abs(worst-source['source_readback']['source_worst_mu_critical'])<.001}}
    return result,{'actual':np.c_[cloud.real,cloud.imag],'prediction':np.c_[subset.real,subset.imag],
                   'threshold':np.array(sweep),'droop':np.array(droop)}
