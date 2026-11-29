import numpy as np
from model import choose,conductance,exhaustive,keep_nodes,metric,reduce


def calculate(cfg,source):
    c,a=cfg['table_VI'],cfg['assumptions']; rating=c['capacities_pu']; published=source['source_readback']
    full=conductance(cfg); a4=reduce(full,list(range(4)))
    # Independently recover all four converter port admittance columns from a unit external forcing experiment.
    exact=np.linalg.inv(np.linalg.inv(full)[:4,:4]); mismatch=max(abs(exact-a4).ravel())
    nominal=np.linalg.eigh(a4); gscr=nominal[0][0]; p=nominal[1][:,0]**2
    numeric=[]
    for k in range(4):
        v=np.eye(4)[k]; h=1e-5; perturb=np.outer(v,v)*h
        numeric.append((np.linalg.eigvalsh(a4+perturb)[0]-np.linalg.eigvalsh(a4-perturb)[0])/(2*h))
    pairs=exhaustive(a4,2,rating); single=exhaustive(a4,1,rating)
    errors=max(max(abs(np.array([x[1] for x in pairs])-published['two_placement_min_eig'])),
               max(abs(np.array([x[1] for x in single])-published['one_placement_min_eig'])))
    strength_data=[]; consistent=0.
    for strength in a['finite_normalized_gfm_admittance']:
        altered=[]
        for pair,_ in pairs:
            copy=full.copy(); copy[list(pair),list(pair)]+=strength
            remaining=keep_nodes(pair)
            ver=np.linalg.eigvalsh(reduce(copy,remaining))[0]
            z=metric(a4,pair,rating,strength)
            consistent=max(consistent,abs(ver-z)); altered.append(z)
        strength_data.append([strength,*altered])
    generator=np.random.default_rng(a['capacity_seed']); table=[]; worst={}
    for i,rr in enumerate(generator.uniform(*a['capacity_variation_bounds'],size=(a['number_of_rating_cases'],4))):
        best_pair,best=max(exhaustive(a4,2,rr),key=lambda x:x[1]); pair1,b1=choose(a4,rr); pair2,b2=choose(a4,rr,True)
        loss1=max(0,(best-b1)/best)*100; loss2=max(0,(best-b2)/best)*100
        table.append([i+1,loss1,loss2])
        if not worst or loss2>worst['objective_gap_percent']:
            worst={'objective_gap_percent':loss2,'ratings':rr.tolist(),'best_pair':[1+v for v in best_pair],
                   'sequential':pair1,'participation':pair2}
    q_direct=np.linalg.eigvalsh(reduce(conductance(cfg,literal=True),list(range(4))))[0]
    best_pair,best=max(pairs,key=lambda x:x[1]); pair1,b1=choose(a4,rating); pair2,b2=choose(a4,rating,True)
    m={'kron_matrix':a4.tolist(),'gscr_all_gfl':gscr,'all_pair_scores':[(list(np.array(v)+1),x) for v,x in pairs],
       'exact_maximizer':[e+1 for e in best_pair],'best_gscr':best,'exact_greedy':pair1,'participation_greedy':pair2,
       'original_rounding_max_abs_error':errors,'published_first_participation_max_error':max(abs(p-published['first_participation'])),
       'independent_kron_residual':mismatch,'derivative_check_error':max(abs(p-numeric)),
       'finite_shur_demo':strength_data,'finite_model_independent_residual':consistent,'literal_table_b_as_susceptance':q_direct,
       'rating_trials_mismatch_counts':[int(sum(x[i]>1e-7 for x in table)) for i in (1,2)],
       'participation_worst_unequal_ratings':worst,
       'checks':{'physics_port_equivalence':mismatch<1e-9,'original_tables_reproduced':errors<8e-5,
                 'participation_equals_finite_difference':max(abs(p-numeric))<1e-7,
                 'three_optimizers_agree_nominal':[e+1 for e in best_pair]==list(pair1)==list(pair2),
                 'finite_pins_network_equivalence':consistent<1e-9,'appendix_impedance_not_susceptance_units':q_direct<.01 and gscr>3}}
    return m,{'pairs':np.c_[np.arange(1,7),[x[1] for x in pairs],published['two_placement_min_eig']],
              'participation':np.c_[np.arange(1,5),p,numeric],'weak':np.array(strength_data),'ratings':np.array(table)}
