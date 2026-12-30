"""edge_formula.py -- the split torus's two-line eigenspace E = span{|0>, |P0>}, |P0> = q^(-1/2) sum_y |y> (2026-12-29).

A state of E other than |0> and |P0> is phi = alpha|0> + beta|P0>, with A = |alpha|, B = |beta|, theta = arg(conj(alpha) beta)
and A^2 + B^2 + 2AB cos(theta)/sqrt q = 1.  Theorem E1 of EDGE_RESULT.md:

    q S = 1 + (q - 1)(|1 - A^2| + |1 - B^2|) + (q - 1)(2AB/sqrt q) I_q(theta),
    I_q(theta) = sum_{z in F_q^*} |cos(theta - pi Tr(z)/p)| = (q/p) J_p(theta) - |cos theta|,
    J_p(theta) = sum_{t mod p} |cos(theta - pi t/p)|.

g0(p) = 1/(p sin(pi/(2p))) is the edge constant: a cat (|a> + |-a>)/sqrt 2 has S = 1 + g0, and J_p <= p g0 (Lemma E2).
"""
import math
import numpy as np


def g0(p):
    return 1.0 / (p * math.sin(math.pi / (2 * p)))


def J(p, th):
    """the fringe sum J_p(theta), from its definition"""
    th = np.asarray(th, float)
    return np.abs(np.cos(th[..., None] - np.pi * np.arange(p) / p)).sum(-1)


def J_piece(p, th):
    """J_p from Lemma E2: cos(theta - theta_k)/sin(pi/(2p)), theta_k the nearest multiple of pi/p"""
    th = np.asarray(th, float)
    k = np.round(th / (np.pi / p))
    return np.cos(th - k * np.pi / p) / math.sin(math.pi / (2 * p))


def I(q, p, th):
    return (q // p) * J(p, th) - np.abs(np.cos(th))


def normalized_AB(q, u, th):
    """A = N cos u, B = N sin u, scaled so that A^2 + B^2 + 2AB cos(theta)/sqrt q = 1"""
    N = 1.0 / np.sqrt(1.0 + np.sin(2 * u) * np.cos(th) / math.sqrt(q))
    return N * np.cos(u), N * np.sin(u)


def S_AB(q, p, A, B, th, Iq=None):
    """Theorem E1: sum|W| of alpha|0> + beta|P0> (normalized)"""
    s = math.sqrt(q)
    if Iq is None:
        Iq = I(q, p, th)
    return (1 + (q - 1) * (np.abs(1 - A * A) + np.abs(1 - B * B)) + (q - 1) * (2 * A * B / s) * Iq) / q


def S_u(q, p, u, th):
    A, B = normalized_AB(q, u, th)
    return S_AB(q, p, A, B, th)


def G(q, p, th, Jp=None):
    """Theorem E3(a): the largest S over the states of E with A, B <= 1 and this theta is 1 + (q - 1)/q G(theta)"""
    s = math.sqrt(q)
    c = np.cos(th)
    if Jp is None:
        Jp = J(p, th)
    return ((q / p) * Jp - 2 * np.maximum(0.0, -c)) / (s + c)


def S_F(q, p):
    """Theorem E3(b): S of the Fourier-minus state (|0> - |P0>)/norm, the best state of E for q >= 25"""
    s = math.sqrt(q)
    return 1 + (s + 1) * (g0(p) - 2 / q)


def S2_bound(q, p):
    """Theorem E3(c): every state of E with A > 1 or B > 1 has S below this (q >= 7)"""
    s = math.sqrt(q)
    return 1 + 1 / q + 1 / s + 4 * (s + 1) * g0(p) / s


def state_vec(q, A, B, th):
    """alpha|0> + beta|P0> with alpha = A, beta = B e^(i theta); index 0 is the field's zero"""
    v = np.full(q, B * np.exp(1j * th) / math.sqrt(q), complex)
    v[0] += A
    return v
