import numpy as np
from scipy.linalg import schur
def ket(i,j,k):
    v=np.zeros(27,dtype=complex); v[i*9+j*3+k]=1; return v
L=[(ket(0,0,0)+ket(1,1,1)+ket(2,2,2))/np.sqrt(3),
   (ket(0,1,2)+ket(1,2,0)+ket(2,0,1))/np.sqrt(3),
   (ket(0,2,1)+ket(1,0,2)+ket(2,1,0))/np.sqrt(3)]
rng=np.random.default_rng(1)
def complete(cols):
    M=np.column_stack(cols+[rng.normal(size=27)+1j*rng.normal(size=27) for _ in range(27-len(cols))])
    Q,R=np.linalg.qr(M)
    # fix phases so first columns equal the given ones
    for i in range(len(cols)):
        ph=np.vdot(Q[:,i],cols[i]); Q[:,i]*=ph/abs(ph)
    return Q
Vin=complete([ket(a,0,0) for a in range(3)])
Vout=complete(L)
U=Vout@Vin.conj().T
assert np.allclose(U@U.conj().T,np.eye(27))
for a in range(3): assert np.allclose(U@ket(a,0,0),L[a])
T,W=schur(U,output='complex'); th=np.angle(np.diag(T))
def Ut(t): return W@np.diag(np.exp(1j*th*t))@W.conj().T
def S(rho):
    ev=np.linalg.eigvalsh((rho+rho.conj().T)/2); ev=ev[ev>1e-12]; return float(-(ev*np.log2(ev)).sum())
def red(psi,keep,dims=(3,3,3,3)):
    n=len(dims); T=psi.reshape(dims); other=[i for i in range(n) if i not in keep]
    T=np.transpose(T,keep+other).reshape(int(np.prod([dims[i] for i in keep])),-1)
    return T@T.conj().T
full=2*np.log2(3)
print("t  partA_alone  B+C_without_A  sum   survives_loss_of_B")
rows=[]
for t in np.linspace(0,1,11):
    u=Ut(t)
    psi=sum(np.kron(np.eye(3)[a], u@ket(a,0,0)) for a in range(3))/np.sqrt(3)  # R,A,B,C
    SR=S(red(psi,[0]))
    IA =SR+S(red(psi,[1]))-S(red(psi,[0,1]))
    IBC=SR+S(red(psi,[2,3]))-S(red(psi,[0,2,3]))
    IAC=SR+S(red(psi,[1,3]))-S(red(psi,[0,1,3]))
    rows.append((t,IA/full,IBC/full,IAC/full))
    print(f"{t:.1f}  {IA/full:.3f}        {IBC/full:.3f}         {(IA+IBC)/full:.3f}  {IAC/full:.3f}")
