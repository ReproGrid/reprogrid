import numpy as np

from model import coefficients,estimates,fft_twd,interpolate,modes,signal_case


def calculate(cfg,source):
    p,a=cfg["source_case"],cfg["assumptions"]
    dt=p["dt_s"]
    existing=p["others_hz"]
    n=1+len(existing)
    steps=[p["frequency_switch_s"],p["amplitude_switch_s"]]
    sensitivity=[]
    main=None
    history=[]
    for snr in a["noise_snr_db"]:
        t,clean,meas,true_freq,true_twd=signal_case(cfg,snr)
        sens=[snr]
        for cyc in a["window_cycles"]:
            half=round(cyc/(2*dt*p["fundamental_hz"][0]))
            points=[]
            for k in range(half,len(t)-half,40):
                seg=meas[k-half:k+half+1]
                u,v=estimates(seg,dt,n,False)
                w,x=estimates(seg,dt,n,True)
                fft = fft_twd(seg,dt) if cyc == 1 else np.nan
                points.append([t[k],u,w,true_freq[k],v,x,true_twd[k],fft])
            trace=np.asarray(points)
            stable=np.ones(len(trace),dtype=bool)
            for step in steps:
                stable &= abs(trace[:,0]-step)>half*dt*1.1
            errs=[float(np.nanmedian(abs(trace[stable,col]-trace[stable,target])))
                  for col,target in [(1,3),(2,3),(4,6),(5,6)]]
            fft_error = float(np.nanmedian(abs(trace[stable,7]-trace[stable,6]))) if cyc == 1 else None
            missings=np.sum(~np.isfinite(trace[stable,1:3]),axis=0).tolist()
            coverage=(len(trace),int(sum(stable)))
            history.append({"snr_db":snr,"cycles":cyc,"frequency_median_error_hz":errs[:2],
                            "twd_median_error_pct_points":[*errs[2:],fft_error],"fundamental_missing_windows":missings,
                            "number_all_steady_windows":coverage})
            sens.extend(errs[:2])
            if snr==35 and cyc==1:
                main=trace
        sensitivity.append(sens)
    win=clean[:165]
    org,org_roots=modes(win,dt,2*n,82)
    fit,fit_roots=modes(interpolate(win),dt/2,4*n,164)
    native_amp=coefficients(win,dt,org)
    fit_amp=coefficients(interpolate(win),dt/2,fit)
    fs=1/dt
    full_sorted=np.array([p["fundamental_hz"][0],*existing])
    low=fit[fit<fs/2]
    high=fit[fit>fs/2]
    base_error=float(max(min(abs(low-f)) for f in full_sorted))
    image_error=float(max(min(abs(high-(fs-f))) for f in full_sorted))
    # Closed-form interleaving of a single complex sinusoid from the same samples.
    carrier=existing[-1]
    x=np.exp(2j*np.pi*carrier*dt*np.arange(len(win)))
    j=np.arange(2*len(x)-1)
    cos=np.cos(np.pi*carrier*dt)
    superposition=np.exp(1j*np.pi*carrier*dt*j)*((1+cos)/2+((1-cos)/2)*(-1.)**j)
    residual=float(max(abs(interpolate(x)-superposition)))
    literal=np.array(existing)-np.round(existing)
    order=np.array(existing)/p["fundamental_hz"][0]
    proper=abs(order-np.round(order))
    tol=p["published_interharmonic_tolerance"]
    half_n=round(.5/(dt*p["fundamental_hz"][0]))
    rank_range=[(half_n//3+1)//2,(half_n//2+1)//2]
    result={"clean_original_frequency_error_hz":float(max(abs(org-full_sorted))),
            "enhanced_baseband_frequency_error_hz":base_error,"enhanced_image_frequency_error_hz":image_error,
            "independent_interleaving_identity_error":residual,
            "original_halfcycle_nominal_max_harmonics":rank_range,"original_case_original_total_components":n,
            "literal_hertz_interharmonic_flags":(abs(literal)>tol).tolist(),
            "normalized_order_interharmonic_flags":(proper>tol).tolist(),
            "declared_noise_scenarios":history,
            "checks":{"original_document_case_size":n==source["source_readback"]["source_original_count_including_fundamental"],
                      "original_hankel_has_sufficient_rank_at_100us":rank_range[0]>=n,
                      "clean_original_and_enhanced_baseband":float(max(abs(org-full_sorted)))<.01 and base_error<.01,
                      "clean_images_are_predictable":image_error<.02 and residual<1e-10,
                      "fractional_order_is_needed":np.sum(proper>tol)>np.sum(abs(literal)>tol)}}
    return result,{"one":main,"sans":np.c_[org,native_amp],"enh":np.c_[fit,fit_amp],"sens":np.asarray(sensitivity)}
