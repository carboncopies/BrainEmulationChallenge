import numpy as np
rng=np.random.default_rng(1)
def ball(R,r,n=400,m=3000):
    s=np.sqrt(rng.random(n))*R; a=rng.random(n)*2*np.pi
    sx,sy=s*np.cos(a),s*np.sin(a)
    q=np.sqrt(rng.random((n,m)))*r; b=rng.random((n,m))*2*np.pi
    x=(sx[:,None]+q*np.cos(b)).ravel(); y=(sy[:,None]+q*np.sin(b)).ravel()
    d=np.hypot(x,y)
    c=(d<R/3).sum()/(np.pi*(R/3)**2); e=((d>=2*R/3)&(d<R)).sum()/(np.pi*(R**2-(2*R/3)**2))
    return c/e
for R,r,lab in [(200,383,'V2T140 int axon'),(200,175,'V2T140 pyr axon'),(200,382,'G300W int axon'),(200,181,'G300W pyr axon'),(120,136,'E4 int axon'),(120,132,'E4 pyr axon'),(200,275,'int dend R200'),(200,585,'pyr dend R200'),(120,309,'E4 int dend'),(120,702,'E4 pyr dend'),(200,50,'compact')]:
    print(lab,R,r,round(ball(R,r),2))
