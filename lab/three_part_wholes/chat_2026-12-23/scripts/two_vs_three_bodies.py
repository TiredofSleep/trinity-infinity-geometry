import numpy as np
from scipy.integrate import solve_ivp
EPS=0.02
def rhs(t,y,m):
    n=len(m); r=y[:2*n].reshape(n,2); v=y[2*n:].reshape(n,2); a=np.zeros_like(r)
    for i in range(n):
        for j in range(n):
            if i!=j:
                d=r[j]-r[i]; a[i]+=m[j]*d/(d@d+EPS**2)**1.5
    return np.concatenate([v.flatten(),a.flatten()])
def run(r0,v0,m,T,ts):
    y0=np.concatenate([np.array(r0,float).flatten(),np.array(v0,float).flatten()])
    y1=y0.copy(); y1[0]+=1e-9
    s0=solve_ivp(rhs,(0,T),y0,args=(m,),t_eval=ts,rtol=1e-12,atol=1e-13,method='DOP853')
    s1=solve_ivp(rhs,(0,T),y1,args=(m,),t_eval=ts,rtol=1e-12,atol=1e-13,method='DOP853')
    n=len(m)
    return np.linalg.norm(s0.y[:2*n]-s1.y[:2*n],axis=0), s0
T=60; ts=np.linspace(0,T,13)
# two bodies: equal masses, bound eccentric orbit
m2=np.array([1.0,1.0])
d2,s2=run([[-1,0],[1,0]],[[0,-0.35],[0,0.35]],m2,T,ts)
# three bodies: equal masses, bound, generic start
m3=np.array([1.0,1.0,1.0])
d3,s3=run([[-1,0],[1,0],[0,0.6]],[[0,-0.45],[0,0.45],[0.25,0]],m3,T,ts)
def energy(s,m):
    n=len(m); E=[]
    for k in range(s.y.shape[1]):
        r=s.y[:2*n,k].reshape(n,2); v=s.y[2*n:,k].reshape(n,2)
        K=0.5*(m[:,None]*v**2).sum(); U=0
        for i in range(n):
            for j in range(i+1,n): U-=m[i]*m[j]/np.sqrt(((r[i]-r[j])**2).sum()+EPS**2)
        E.append(K+U)
    return np.array(E)
E2=energy(s2,m2); E3=energy(s3,m3)
print("energy drift two:",abs(E2-E2[0]).max()," three:",abs(E3-E3[0]).max()," E3=",E3[0])
print("max extent three:",np.abs(s3.y[:6]).max())
print("t    two-body sep   three-body sep")
for t,a,b in zip(ts,d2,d3): print(f"{t:5.1f}  {a:.3e}     {b:.3e}")
print("growth factor two:",d2[-1]/1e-9," three:",d3[-1]/1e-9)
