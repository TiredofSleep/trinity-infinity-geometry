import numpy as np, itertools
# --- Experiment A: loss of parts. Each part is lost (flagged) with probability p.
def ket3(i,j,k):
    v=np.zeros(27,dtype=complex); v[i*9+j*3+k]=1; return v
L=[(ket3(0,0,0)+ket3(1,1,1)+ket3(2,2,2))/np.sqrt(3),
   (ket3(0,1,2)+ket3(1,2,0)+ket3(2,0,1))/np.sqrt(3),
   (ket3(0,2,1)+ket3(1,0,2)+ket3(2,1,0))/np.sqrt(3)]
def S(rho):
    ev=np.linalg.eigvalsh((rho+rho.conj().T)/2); ev=ev[ev>1e-13]; return float(-(ev*np.log2(ev)).sum())
def ptrace(rho,dims,keep):
    n=len(dims); r=rho.reshape(dims+dims)
    for i in sorted([i for i in range(n) if i not in keep],reverse=True):
        r=np.trace(r,axis1=i,axis2=i+r.ndim//2)
    d=int(np.prod([dims[i] for i in keep])); return r.reshape(d,d)
# pure state of R + 3 parts (each part embedded in dim 4: level 3 = "lost" flag)
psi=np.zeros((3,4,4,4),dtype=complex)
for a in range(3):
    psi[a,:3,:3,:3]+=L[a].reshape(3,3,3)/np.sqrt(3)
rho0=np.outer(psi.flatten(),psi.flatten().conj())
dims=[3,4,4,4]
def erase(rho,part):
    # replace part by flag state |3><3|
    keep=[i for i in range(4) if i!=part]
    r=ptrace(rho,dims,keep)                       # order of remaining preserved
    d=[dims[i] for i in keep]
    r=r.reshape(d+d)
    flag=np.zeros((4,4)); flag[3,3]=1
    out=np.tensordot(r,flag,axes=0)               # indices: keep..., keep'..., f, f'
    # move f to position 'part' among kets and f' among bras
    n=3
    order=list(range(n))+[2*n]; order.insert(part, order.pop())   # kets
    order2=list(range(n,2*n))+[2*n+1]; order2.insert(part, order2.pop())
    out=np.transpose(out,order+order2)
    return out.reshape(192,192)
def state(p):
    rho=np.zeros((192,192),dtype=complex)
    for lost in itertools.product([0,1],repeat=3):
        w=np.prod([p if l else 1-p for l in lost]); r=rho0
        for i,l in enumerate(lost):
            if l: r=erase(r,i+1)
        rho+=w*r
    return rho
full=2*np.log2(3)
print("p     simulated   formula(3)   lone")
for p in [0,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1.0]:
    rho=state(p)
    I=(S(ptrace(rho,dims,[0]))+S(ptrace(rho,dims,[1,2,3]))-S(rho))/full
    f3=(1-p)**2*(1+2*p)
    print(f"{p:.1f}   {I:.4f}      {f3:.4f}       {1-p:.3f}")

# --- Temperature version. ASSUMPTION: loss probability p = exp(-gap/T) (Arrhenius, gap = 1).
# The five-part figure is the closed formula for a code that survives any two losses; it is NOT simulated.
from math import comb, exp, log
print("T/gap  p(T)   lone   three   five(formula)")
for T in [0.2,0.4,0.6,0.8,1.0,1.2,1.44,1.7,2.0,2.5,3.0]:
    p=exp(-1/T)
    f3=(1-p)**2*(1+2*p); f5=sum(comb(5,k)*p**k*(1-p)**(5-k) for k in range(3))
    print(f"{T:.2f}  {p:.3f}  {1-p:.3f}  {f3:.3f}  {f5:.3f}")
print("crossover: p = 1/2, i.e. T/gap =", 1/log(2))
