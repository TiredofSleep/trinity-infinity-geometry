import numpy as np
d=3
def ket(i,j,k):
    v=np.zeros(27,dtype=complex); v[i*9+j*3+k]=1; return v
L=[ (ket(0,0,0)+ket(1,1,1)+ket(2,2,2))/np.sqrt(3),
    (ket(0,1,2)+ket(1,2,0)+ket(2,0,1))/np.sqrt(3),
    (ket(0,2,1)+ket(1,0,2)+ket(2,1,0))/np.sqrt(3)]
def enc(a): 
    a=np.array(a,dtype=complex); a/=np.linalg.norm(a); return sum(a[i]*L[i] for i in range(3))
def reduced(psi, keep):
    T=psi.reshape(3,3,3); other=[i for i in range(3) if i not in keep]
    T=np.transpose(T, keep+other).reshape(3**len(keep), 3**len(other))
    return T@T.conj().T
def tdist(r,s):
    ev=np.linalg.eigvalsh(r-s); return 0.5*np.abs(ev).sum()
rng=np.random.default_rng(0)
# 1) single qutrit carries nothing: reduced state = I/3 for random logical states
worst=0
for _ in range(200):
    a=rng.normal(size=3)+1j*rng.normal(size=3); psi=enc(a)
    for q in range(3): worst=max(worst, np.abs(reduced(psi,[q])-np.eye(3)/3).max())
print("max deviation of any single part from pure noise:", f"{worst:.2e}")
# 2) any two parts hold everything: orthogonal logical states stay perfectly distinguishable
tests=[([1,0,0],[0,1,0]),([1,1,0],[1,-1,0]),([1,1j,0],[1,-1j,0]),([1,1,1],[1,np.exp(2j*np.pi/3),np.exp(4j*np.pi/3)])]
for pair in [[0,1],[0,2],[1,2]]:
    ds=[tdist(reduced(enc(a),pair),reduced(enc(b),pair)) for a,b in tests]
    print("parts",pair,"distinguishability of orthogonal messages:",[f"{x:.3f}" for x in ds])
