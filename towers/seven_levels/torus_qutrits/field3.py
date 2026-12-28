"""F_q, q = 3^k, for the torus-state proof.  The same rule as knots.field: c is the first monic polynomial of degree k (in
product order, c_0 != 0) with no monic factor of degree 1..k/2; z is the first element, in product order, whose powers
z^0 .. z^(q-2) are all different.  That one table is a certificate on its own: q - 1 different powers of z fill the q - 1
nonzero elements, so every nonzero element is a unit (c is irreducible) and z generates F_q^*.  Nothing is factored.

An element is an integer index = sum_j v_j 3^(k-1-j), where v_0 .. v_{k-1} are its coefficients on 1, t, .., t^(k-1)
(the order knots.py and size_check.py use), so an array indexed this way reshapes to (3,)*k with v_0 the slowest axis."""
import itertools
import numpy as np


def poly_rem(a, f):
    a = [x % 3 for x in a]
    df = len(f) - 1
    for top in range(len(a) - 1, df - 1, -1):
        c = a[top]
        if c:
            for i in range(df + 1):
                a[top - df + i] = (a[top - df + i] - c * f[i]) % 3
    return a[:df]


def first_irreducible(k):
    if k == 1:
        return [0, 1]
    for t in itertools.product(range(3), repeat=k):
        if t[0] == 0:
            continue
        c = list(t) + [1]
        if all(any(poly_rem(c, list(s) + [1])) for d in range(1, k // 2 + 1)
               for s in itertools.product(range(3), repeat=d)):
            return c
    raise RuntimeError("no irreducible polynomial found")


class Field:
    def __init__(self, k):
        self.k = k
        self.q = q = 3 ** k
        self.c = c = first_irreducible(k)
        Mt = np.zeros((k, k), np.int64)                       # multiplication by t on the basis 1, t, .., t^(k-1)
        for j in range(k - 1):
            Mt[j + 1, j] = 1
        Mt[:, k - 1] = (-np.array(c[:k])) % 3
        pw = [np.eye(k, dtype=np.int64)]
        for _ in range(1, k):
            pw.append(pw[-1] @ Mt % 3)
        self.wts = wts = 3 ** np.arange(k - 1, -1, -1, dtype=np.int64)
        for e in itertools.product(range(3), repeat=k):
            if not any(e):
                continue
            Mz = sum(int(e[i]) * pw[i] for i in range(k)) % 3
            P = np.zeros((q - 1, k), np.int64)
            P[0, 0] = 1
            b, Mb = 1, Mz.copy()
            while b < q - 1:
                n = min(b, q - 1 - b)
                P[b:b + n] = P[:n] @ Mb.T % 3
                b += n
                Mb = Mb @ Mb % 3
            ex = P @ wts
            if (ex > 0).all() and np.unique(ex).size == q - 1:
                break
        else:
            raise RuntimeError("no generator found")
        self.z = list(e)
        self.ex = ex                                           # ex[i] = index of z^i, i = 0 .. q-2
        self.lg = np.full(q, -1, np.int64)
        self.lg[ex] = np.arange(q - 1)                         # lg[x] = the exponent i with z^i = x; lg[0] = -1
        tvec = np.array([int(np.trace(pw[j])) % 3 for j in range(k)], np.int64)     # Tr(t^j)
        self.coords = np.array(np.unravel_index(np.arange(q), (3,) * k), np.int64).T  # (q, k), v_0 first
        self.tr = self.coords @ tvec % 3                       # Tr(x) for every index x
        one_minus = (np.eye(1, k, 0, dtype=np.int64)[0] - self.coords) % 3
        self.one_minus = one_minus @ wts                       # index of 1 - x
        self.neg = ((-self.coords) % 3) @ wts                  # index of -x
        self.one = int(ex[0])
        assert self.one == 3 ** (k - 1) and self.lg[self.one] == 0
