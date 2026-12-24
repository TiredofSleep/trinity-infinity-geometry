import numpy as np, itertools
def rho_pair(psi, d):
    # psi: 3-party state, each of dim d; trace out third party
    T = psi.reshape(d,d,d)
    M = T.reshape(d*d, d)
    return M @ M.conj().T
def negativity(rho, d):
    R = rho.reshape(d,d,d,d).transpose(0,3,2,1).reshape(d*d,d*d)  # partial transpose on B
    ev = np.linalg.eigvalsh((R+R.conj().T)/2)
    return float(-ev[ev<0].sum())
def purity(rho): return float(np.trace(rho@rho).real)
# GHZ and W (qubits)
ghz = np.zeros(8); ghz[0]=ghz[7]=1/np.sqrt(2)
w = np.zeros(8); w[1]=w[2]=w[4]=1/np.sqrt(3)
# colour singlet: epsilon_ijk |ijk>/sqrt(6) (qutrits)
eps = np.zeros((3,3,3))
for p in itertools.permutations(range(3)):
    sign = np.linalg.det(np.eye(3)[list(p)])
    eps[p]=sign
col = eps.flatten()/np.sqrt(6)
for name,psi,d in [("GHZ",ghz,2),("W",w,2),("colour singlet",col,3)]:
    r = rho_pair(psi,d)
    # single-party reduced state
    T = psi.reshape(d,d*d); r1 = T@T.conj().T
    print(f"{name:15s} pair negativity={negativity(r,d):.4f}  pair purity={purity(r):.4f}  single-party state = identity/{d}? {np.allclose(r1,np.eye(d)/d)}")
