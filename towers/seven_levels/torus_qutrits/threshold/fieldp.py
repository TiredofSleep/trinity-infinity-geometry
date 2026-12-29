"""F_q, q = p^k, any odd prime p given explicitly, by the same rule as ../field3.py.  c is the first monic polynomial of
degree k (in product order, c_0 != 0) with no monic factor of degree 1..k/2 (for k = 1, c = t, so F_q = F_p).  z is the first
element, in product order, whose powers z^0 .. z^(q-2) are all different.  That one table is the certificate: q - 1
different powers fill the q - 1 nonzero elements, so the ring is a field and z generates F_q^*.  Nothing is factored.
An element is an index sum_j v_j p^(k-1-j), v_j its coefficient on t^j, so arrays reshape to (p,)*k with v_0 slowest."""
import itertools
import numpy as np


def poly_rem(a, f, p):
    a = [x % p for x in a]
    df = len(f) - 1
    for top in range(len(a) - 1, df - 1, -1):
        c = a[top]
        if c:
            for i in range(df + 1):
                a[top - df + i] = (a[top - df + i] - c * f[i]) % p
    return a[:df]


def first_irreducible(p, k):
    if k == 1:
        return [0, 1]
    for t in itertools.product(range(p), repeat=k):
        if t[0] == 0:
            continue
        c = list(t) + [1]
        if all(any(poly_rem(c, list(s) + [1], p)) for d in range(1, k // 2 + 1)
               for s in itertools.product(range(p), repeat=d)):
            return c
    raise RuntimeError("no irreducible polynomial found")


class Field:
    def __init__(self, p, k):
        self.p, self.k = p, k
        self.q = q = p ** k
        self.c = c = first_irreducible(p, k)
        Mt = np.zeros((k, k), np.int64)
        for j in range(k - 1):
            Mt[j + 1, j] = 1
        Mt[:, k - 1] = (-np.array(c[:k])) % p
        pw = [np.eye(k, dtype=np.int64)]
        for _ in range(1, k):
            pw.append(pw[-1] @ Mt % p)
        self.wts = wts = p ** np.arange(k - 1, -1, -1, dtype=np.int64)
        for e in itertools.product(range(p), repeat=k):
            if not any(e):
                continue
            Mz = sum(int(e[i]) * pw[i] for i in range(k)) % p
            P = np.zeros((q - 1, k), np.int64)
            P[0, 0] = 1
            b, Mb = 1, Mz.copy()
            while b < q - 1:
                n = min(b, q - 1 - b)
                P[b:b + n] = P[:n] @ Mb.T % p
                b += n
                Mb = Mb @ Mb % p
            ex = P @ wts
            if (ex > 0).all() and np.unique(ex).size == q - 1:
                break
        else:
            raise RuntimeError("no generator found")
        self.z = list(e)
        self.ex = ex                                           # ex[i] = index of z^i
        self.lg = np.full(q, -1, np.int64)
        self.lg[ex] = np.arange(q - 1)                         # lg[x] = the exponent i with z^i = x; lg[0] = -1
        self.coords = np.array(np.unravel_index(np.arange(q), (p,) * k), np.int64).T
        one_minus = (np.eye(1, k, 0, dtype=np.int64)[0] - self.coords) % p
        self.one_minus = one_minus @ wts                       # index of 1 - x
        self.one = int(ex[0])
        assert self.one == p ** (k - 1) and self.lg[self.one] == 0
