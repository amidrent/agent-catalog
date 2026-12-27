"""Shared exact mathematical core for the 10-scene ManimGL 1.7.2 v2 evaluation suite.

Zero external dependency required for standalone verification (`python3 verify_eval_math.py`);
automatically supports NumPy batch arrays when imported inside `manim-cube/.venv`.
"""

from __future__ import annotations

import cmath
import math
from typing import Callable, Sequence

try:
    import numpy as np  # type: ignore
except ImportError:  # pragma: no cover - stdlib fallback for system python3
    np = None

# 1. Optimization: Silver-7 Stepsizes vs 1/L GD + KKT Geometry
OPT_Q = (1.0, 8.0)
OPT_L = 8.0
OPT_X0 = (2.0, 1.0)
SILVER_7_FACTORS = (
    math.sqrt(2.0),
    2.0,
    math.sqrt(2.0),
    2.0 + math.sqrt(2.0),
    math.sqrt(2.0),
    2.0,
    math.sqrt(2.0),
)
SILVER_7_STEPS = tuple(h / OPT_L for h in SILVER_7_FACTORS)
GD_7_STEPS = tuple(1.0 / OPT_L for _ in range(7))


def opt_f(x: Sequence[float]) -> float:
    return 0.5 * (OPT_Q[0] * float(x[0]) ** 2 + OPT_Q[1] * float(x[1]) ** 2)


def opt_grad(x: Sequence[float]) -> tuple[float, float]:
    return (OPT_Q[0] * float(x[0]), OPT_Q[1] * float(x[1]))


def opt_rollout(
    steps: Sequence[float],
    x0: Sequence[float] = OPT_X0,
) -> list[tuple[float, float]]:
    cur = (float(x0[0]), float(x0[1]))
    pts = [cur]
    for a in steps:
        gx, gy = opt_grad(cur)
        cur = (cur[0] - float(a) * gx, cur[1] - float(a) * gy)
        pts.append(cur)
    return pts


# Constraint g(x, y) = 2x + 3y - 2 >= 0 (active line 2x + 3y = 2)
KKT_A = (2.0, 3.0)
KKT_B = 2.0


def opt_kkt_solution() -> tuple[tuple[float, float], float]:
    # Solve Q x = mu * a, a^T x = b  =>  mu = b / (a^T Q^{-1} a)
    inv_q_a = (KKT_A[0] / OPT_Q[0], KKT_A[1] / OPT_Q[1])
    mu = KKT_B / (KKT_A[0] * inv_q_a[0] + KKT_A[1] * inv_q_a[1])
    x_star = (mu * inv_q_a[0], mu * inv_q_a[1])
    return x_star, mu


# 2. ML: Transformer Self-Attention (3b1b column-oriented K-row x Q-col layout)
ATTN_TOKENS = ["blue", "fluffy", "creature", "roamed"]
ATTN_RAW_LOGITS = [
    [2.10, 1.40, 2.65, 0.30],
    [0.40, 2.30, 2.97, 0.65],
    [-1.20, 0.55, 0.60, 2.20],
    [0.10, -0.40, 0.90, 1.50],
]


def causal_column_softmax(logits: Sequence[Sequence[float]] = ATTN_RAW_LOGITS) -> list[list[float]]:
    """Compute column-wise softmax with causal mask (key row r > query col c -> -inf)."""
    n = len(logits)
    probs = [[0.0 for _ in range(n)] for _ in range(n)]
    for c in range(n):
        col = [float(logits[r][c]) for r in range(c + 1)]
        m = max(col)
        exps = [math.exp(v - m) for v in col]
        denom = sum(exps)
        for r in range(c + 1):
            probs[r][c] = exps[r] / denom
    return probs


# 3. 3D / WGSL: Spherical Tangent Field on S^2 + Wave Intensity
def sphere_tangent_field(pts):
    """Tangent velocity field v(p) = z_hat x p = (-y, x, 0), supports 1D or (N, 3) arrays."""
    if np is not None and isinstance(pts, np.ndarray):
        single = pts.ndim == 1
        a = pts[None, :] if single else pts
        out = np.column_stack((-a[:, 1], a[:, 0], np.zeros(len(a), dtype=float)))
        return out[0] if single else out
    if len(pts) == 3 and not isinstance(pts[0], (list, tuple)):
        return (-float(pts[1]), float(pts[0]), 0.0)
    return [(-float(p[1]), float(p[0]), 0.0) for p in pts]


def wave_intensity(x: float, y: float, t: float, k: float = 3.2, omega: float = 4.0) -> float:
    r = math.hypot(x, y)
    return 0.5 * (1.0 + math.cos(k * r - omega * t))


# 4. Linear Algebra: Basis & Signed Determinant
LINALG_M_POS = ((2.0, 1.0), (0.5, 1.5))   # det = +2.5
LINALG_M_NEG = ((1.0, 2.0), (1.5, 0.5))   # det = -2.5


def det2x2(m: Sequence[Sequence[float]]) -> float:
    return float(m[0][0]) * float(m[1][1]) - float(m[0][1]) * float(m[1][0])


# 5. Calculus: Local Linearity & FTC Integral
def calc_f(x: float) -> float:
    return 0.25 * x * x + 0.5


def calc_df(x: float) -> float:
    return 0.5 * x


def calc_integral_0_to(b: float) -> float:
    return (b**3) / 12.0 + 0.5 * b


# 6. Probability: Bayes via Unit Square Areas
BAYES_PRIOR_H = 0.20
BAYES_LIK_E_GIVEN_H = 0.85
BAYES_LIK_E_GIVEN_NOT_H = 0.15


def bayes_areas() -> dict[str, float]:
    p_h_e = BAYES_PRIOR_H * BAYES_LIK_E_GIVEN_H
    p_nh_e = (1.0 - BAYES_PRIOR_H) * BAYES_LIK_E_GIVEN_NOT_H
    p_e = p_h_e + p_nh_e
    return {
        "p_h_and_e": p_h_e,
        "p_not_h_and_e": p_nh_e,
        "p_e": p_e,
        "posterior": p_h_e / p_e,
    }


# 7. Conformal Map: Complex Exponential w -> exp(w) (exact scene coordinate composition)
CONFORMAL_W_ORIGIN = (3.1, 0.15, 0.0)
CONFORMAL_W_UNIT = 1.50  # Strictly isotropic: x_span=1.2 -> w=1.8, y_span=2.4 -> h=3.6
CONFORMAL_OUT_ORIGIN = (2.25, 0.15, 0.0)
CONFORMAL_OUT_SCALE = 1.20


def conformal_exp(z: complex) -> complex:
    return cmath.exp(z)


def scene_conformal_exp_point(
    pt: Sequence[float],
    origin_w: Sequence[float] = CONFORMAL_W_ORIGIN,
    unit_w: float = CONFORMAL_W_UNIT,
    origin_out: Sequence[float] = CONFORMAL_OUT_ORIGIN,
    scale_out: float = CONFORMAL_OUT_SCALE,
) -> tuple[float, float, float]:
    """Exact scene-space composition: scene point -> isotropic ComplexPlane w -> exp(w) -> target."""
    wx = (float(pt[0]) - float(origin_w[0])) / unit_w
    wy = (float(pt[1]) - float(origin_w[1])) / unit_w
    z = conformal_exp(complex(wx, wy))
    return (
        float(origin_out[0]) + z.real * scale_out,
        float(origin_out[1]) + z.imag * scale_out,
        0.0,
    )


def log_polar_uv(u: float, v: float) -> tuple[float, float]:
    """Invertible smooth UV remap for TexturedSurface.set_image_coords_by_uv_func."""
    r = math.exp(-math.log(3.0) * (1.0 - v))
    theta = 2.0 * math.pi * u
    u_img = 0.5 + 0.44 * r * math.cos(theta)
    v_img = 0.5 + 0.44 * r * math.sin(theta)
    return (u_img, v_img)


# 8. Dynamical System: Damped Nonlinear Pendulum
PENDULUM_MU = 0.25


def pendulum_ode(pts):
    """Damped pendulum RHS supporting both 1D points (StreamLines/RK4) and (N, 2) arrays (VectorField)."""
    if np is not None and isinstance(pts, np.ndarray):
        single = pts.ndim == 1
        a = pts[None, :] if single else pts
        theta, omega = a[:, 0], a[:, 1]
        out = np.column_stack((omega, -np.sin(theta) - PENDULUM_MU * omega))
        return out[0] if single else out
    theta, omega = float(pts[0]), float(pts[1])
    return (omega, -math.sin(theta) - PENDULUM_MU * omega)


def pendulum_energy(theta: float, omega: float) -> float:
    return 0.5 * omega * omega + (1.0 - math.cos(theta))


def integrate_rk4(
    rhs: Callable[[Sequence[float]], Sequence[float]],
    y0: Sequence[float],
    t_end: float,
    dt: float = 0.01,
) -> tuple[list[float], list[tuple[float, float]]]:
    steps = int(round(t_end / dt))
    h = t_end / steps
    ts = [i * h for i in range(steps + 1)]
    cur = (float(y0[0]), float(y0[1]))
    ys = [cur]
    for _ in range(steps):
        k1 = rhs(cur)
        k2 = rhs((cur[0] + 0.5 * h * float(k1[0]), cur[1] + 0.5 * h * float(k1[1])))
        k3 = rhs((cur[0] + 0.5 * h * float(k2[0]), cur[1] + 0.5 * h * float(k2[1])))
        k4 = rhs((cur[0] + h * float(k3[0]), cur[1] + h * float(k3[1])))
        cur = (
            cur[0] + (h / 6.0) * (float(k1[0]) + 2.0 * float(k2[0]) + 2.0 * float(k3[0]) + float(k4[0])),
            cur[1] + (h / 6.0) * (float(k1[1]) + 2.0 * float(k2[1]) + 2.0 * float(k3[1]) + float(k4[1])),
        )
        ys.append(cur)
    return ts, ys


# 9. Information Theory: Optimal Prefix Code & Shannon Entropy
ENTROPY_SYMBOLS = ("A", "B", "C", "D")
ENTROPY_PROBS = (0.5, 0.25, 0.125, 0.125)
ENTROPY_CODES = ("0", "10", "110", "111")
ENTROPY_LENGTHS = tuple(float(len(c)) for c in ENTROPY_CODES)


def shannon_entropy(probs: Sequence[float] = ENTROPY_PROBS) -> float:
    return float(-sum(p * math.log2(p) for p in probs))


def expected_code_length(
    probs: Sequence[float] = ENTROPY_PROBS,
    lengths: Sequence[float] = ENTROPY_LENGTHS,
) -> float:
    return float(sum(p * ell for p, ell in zip(probs, lengths)))


# 10. Optimal Control: Pontryagin Maximum Principle (Time-Optimal Double Integrator)
PMP_X0 = (2.0, 0.0)
PMP_TS = math.sqrt(2.0)            # Exact switching time
PMP_T_STAR = 2.0 * math.sqrt(2.0)  # Exact minimum arrival time


def pmp_state(t: float) -> tuple[float, float, float]:
    """Return exact (x1, x2, u) for time-optimal control from (2, 0) to (0, 0).

    Follows right-continuous switching convention at the measure-zero instant t_s = sqrt(2):
    u*(t) = -1 on [0, t_s), u*(t) = +1 on [t_s, T*], matching sign(psi_2(t)) almost everywhere.
    """
    if t < PMP_TS:
        x1 = 2.0 - 0.5 * t * t
        x2 = -t
        u = -1.0
    else:
        rem = t - PMP_T_STAR
        x1 = 0.5 * rem * rem
        x2 = rem
        u = 1.0
    return x1, x2, u


def pmp_adjoint(t: float) -> tuple[float, float]:
    """Exact adjoint covector (psi1, psi2) normalized so H(x*, psi*, u*) == 0."""
    psi1 = -1.0 / math.sqrt(2.0)
    psi2 = (t - PMP_TS) / math.sqrt(2.0)
    return psi1, psi2


def pmp_hamiltonian(x1: float, x2: float, psi1: float, psi2: float, u: float) -> float:
    """Pontryagin Hamiltonian H = psi1 * x2 + psi2 * u - 1 (with psi0 = -1)."""
    del x1
    return psi1 * x2 + psi2 * u - 1.0
