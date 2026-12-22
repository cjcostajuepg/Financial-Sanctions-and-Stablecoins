import glob,re,numpy as np,scipy.io as sio
res={}
for f in glob.glob('sel/dgp*_seed*_m1.mat'):
    g,n=re.findall(r'dgp(\d)_seed(\d+)',f)[0]
    f2=f.replace('_m1.mat','_m2.mat')
    try: m1=float(sio.loadmat(f)['ml'].ravel()[0]); m2=float(sio.loadmat(f2)['ml'].ravel()[0])
    except Exception: continue
    res.setdefault(g,[]).append(m2-m1)
for g,v in sorted(res.items()):
    v=np.array(v); ok=np.isfinite(v); v=v[ok]
    print(f"DGP M{g}: n={len(v)} (nonfinite {np.sum(~ok)}) share BF21>0: {np.mean(v>0):.3f}, >log(10)? {np.mean(v>np.log(10)):.3f}, <-log(10): {np.mean(v<-np.log(10)):.3f}, median {np.median(v):.1f}, p10 {np.percentile(v,10):.1f}, p90 {np.percentile(v,90):.1f}")
