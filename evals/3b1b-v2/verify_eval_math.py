#!/usr/bin/env python3
"""Independent stdlib Python mathematical oracle auditing all 10 ManimGL v2 eval scenes.

Runs cleanly under bare `python3` (zero third-party dependencies) as well as inside
`manim-cube/.venv/bin/python`. Re-derives every formula, trajectory, determinant,
integral, probability, Cauchy-Riemann conformal Jacobian, Lyapunov energy decay,
Shannon entropy sum, and Pontryagin Hamiltonian identity displayed in
`evals/3b1b-v2/scenes/01..10_*.py`.
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

SCENES_DIR = Path(__file__).resolve().parent / "scenes"
sys.path.insert(0, str(SCENES_DIR))
import eval_math_core as core


def verify_01_optimization() -> str:
    gd_pts = core.opt_rollout(core.GD_7_STEPS)
    sil_pts = core.opt_rollout(core.SILVER_7_STEPS)
    expected_gd_x7 = (2.0 * (7.0 / 8.0) ** 7, 0.0)
    assert math.isclose(gd_pts[-1][0], expected_gd_x7[0], abs_tol=1e-12)
    assert math.isclose(gd_pts[-1][1], expected_gd_x7[1], abs_tol=1e-12)
    gd_loss = core.opt_f(gd_pts[-1])
    sil_loss = core.opt_f(sil_pts[-1])
    assert sil_loss < gd_loss / 4.0, f"Expected strong Silver-7 gain, got {gd_loss/sil_loss:.2f}x"

    x_star, mu = core.opt_kkt_solution()
    assert math.isclose(mu, 16.0 / 41.0, rel_tol=1e-12)
    assert math.isclose(x_star[0], 32.0 / 41.0, abs_tol=1e-12)
    assert math.isclose(x_star[1], 6.0 / 41.0, abs_tol=1e-12)
    assert math.isclose(core.KKT_A[0] * x_star[0] + core.KKT_A[1] * x_star[1] - core.KKT_B, 0.0, abs_tol=1e-12)
    assert mu > 0.0
    gx, gy = core.opt_grad(x_star)
    assert math.isclose(gx, mu * core.KKT_A[0], abs_tol=1e-12)
    assert math.isclose(gy, mu * core.KKT_A[1], abs_tol=1e-12)
    # Verify KKT boundary endpoints on plot box x in [-0.5, 2.5], y in [-0.5, 1.5]
    x_left_y = (core.KKT_B - core.KKT_A[0] * (-0.5)) / core.KKT_A[1]
    y_bot_x = (core.KKT_B - core.KKT_A[1] * (-0.5)) / core.KKT_A[0]
    assert math.isclose(x_left_y, 1.0, abs_tol=1e-12)
    assert math.isclose(y_bot_x, 1.75, abs_tol=1e-12)
    return f"GD f(x7)={gd_loss:.4f}, Silver-7 f(x7)={sil_loss:.4f} ({gd_loss/sil_loss:.2f}x), KKT mu*={mu:.4f}"


def verify_02_attention() -> str:
    probs = core.causal_column_softmax(core.ATTN_RAW_LOGITS)
    n = len(probs)
    for c in range(n):
        col_sum = sum(probs[r][c] for r in range(n))
        assert math.isclose(col_sum, 1.0, abs_tol=1e-15)
        for r in range(c + 1, n):
            assert probs[r][c] == 0.0, f"Causal leakage at ({r},{c})"
    raw_c2 = [2.65, 2.97, 0.60]
    m = max(raw_c2)
    exps = [math.exp(v - m) for v in raw_c2]
    ref_c2 = [e / sum(exps) for e in exps]
    for r in range(3):
        assert math.isclose(probs[r][2], ref_c2[r], abs_tol=1e-15)
    # Also assert 2-decimal displayed weights sum cleanly to 1.00
    assert math.isclose(sum(round(x, 2) for x in ref_c2), 1.00, abs_tol=1e-9)
    # Independent cross-check vs standard row-oriented Vaswani causal attention:
    # S_row = (K Q^T)^T = Q K^T with mask j > i -> -inf; O_row = softmax_row(S_row) @ V must equal A^T V
    v_vecs = [(1.0, 0.0), (0.0, 1.0), (1.0, 1.0), (-1.0, 2.0)]
    for i in range(n):
        row_logits = [core.ATTN_RAW_LOGITS[j][i] for j in range(i + 1)]
        rm = max(row_logits)
        rexps = [math.exp(v - rm) for v in row_logits]
        rsum = sum(rexps)
        row_probs = [e / rsum for e in rexps]
        for dim in (0, 1):
            o_row_val = sum(row_probs[j] * v_vecs[j][dim] for j in range(i + 1))
            o_col_at_v = sum(probs[r][i] * v_vecs[r][dim] for r in range(n))
            assert math.isclose(o_row_val, o_col_at_v, abs_tol=1e-14)
    return f"4x4 causal A=softmax_col(KQ^T/sqrt(d)+M), O=A^TV == row-softmax V (err<1e-14); col2=[{ref_c2[0]:.3f}, {ref_c2[1]:.3f}, {ref_c2[2]:.3f}, 0]"


def verify_03_sphere_wgsl() -> str:
    rng = random.Random(42)
    max_dot = 0.0
    max_dir_err = 0.0
    # Verify exact signed orientation v(p) = z_hat x p = (-y, x, 0) (NOT p x z_hat!)
    assert core.sphere_tangent_field((1.0, 0.0, 0.0)) == (0.0, 1.0, 0.0)
    assert core.sphere_tangent_field((0.0, 1.0, 0.0)) == (-1.0, 0.0, 0.0)
    for _ in range(500):
        x, y, z = rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)
        norm = math.sqrt(x * x + y * y + z * z)
        p = (x / norm, y / norm, z / norm)
        v = core.sphere_tangent_field(p)
        expected = (-p[1], p[0], 0.0)  # z_hat x p
        max_dir_err = max(max_dir_err, math.hypot(v[0] - expected[0], v[1] - expected[1], v[2] - expected[2]))
        dot = abs(p[0] * v[0] + p[1] * v[1] + p[2] * v[2])
        max_dot = max(max_dot, dot)
    assert max_dir_err < 1e-14
    assert max_dot < 1e-14
    assert core.sphere_tangent_field((0.0, 0.0, 1.0)) == (0.0, 0.0, 0.0)
    assert core.sphere_tangent_field((0.0, 0.0, -1.0)) == (0.0, 0.0, 0.0)
    vals = [core.wave_intensity(x, y, t) for x in (-1.5, 0.0, 2.0) for y in (-1.0, 1.0) for t in (0.0, 0.5, 1.2)]
    assert all(0.0 <= v <= 1.0 for v in vals)
    return f"500 S^2 checks: v(p)=z_hat x p exact (err={max_dir_err:.1e}, max|p.v|={max_dot:.1e}); poles & wave OK"


def verify_04_linalg() -> str:
    det_pos = core.det2x2(core.LINALG_M_POS)
    det_neg = core.det2x2(core.LINALG_M_NEG)
    assert math.isclose(det_pos, 2.5, abs_tol=1e-12)
    assert math.isclose(det_neg, -2.5, abs_tol=1e-12)
    for m, expected in ((core.LINALG_M_POS, 2.5), (core.LINALG_M_NEG, -2.5)):
        i_img = (m[0][0], m[1][0])
        j_img = (m[0][1], m[1][1])
        signed_area = i_img[0] * j_img[1] - i_img[1] * j_img[0]
        assert math.isclose(signed_area, expected, abs_tol=1e-12)
    return f"det(A)=+{det_pos:.1f}, det(B)={det_neg:.1f} verified via basis cross-product area"


def verify_05_calculus() -> str:
    x0 = 2.0
    eps = 1e-7
    num_df = (core.calc_f(x0 + eps) - core.calc_f(x0 - eps)) / (2.0 * eps)
    assert math.isclose(core.calc_df(x0), 1.0, abs_tol=1e-12)
    assert math.isclose(num_df, core.calc_df(x0), abs_tol=1e-9)
    n_steps = 600
    h = 3.0 / n_steps
    ys = [core.calc_f(i * h) for i in range(n_steps + 1)]
    simpson = (h / 3.0) * (ys[0] + ys[-1] + 4.0 * sum(ys[1:-1:2]) + 2.0 * sum(ys[2:-2:2]))
    exact = core.calc_integral_0_to(3.0)
    assert math.isclose(exact, 3.75, abs_tol=1e-12)
    assert math.isclose(simpson, exact, abs_tol=1e-10)
    return f"f'(2)={core.calc_df(x0):.2f} (num={num_df:.6f}), int_0^3 f={exact:.2f} (Simpson={simpson:.6f})"


def verify_06_bayes() -> str:
    st = core.bayes_areas()
    assert math.isclose(st["p_h_and_e"], 0.17, abs_tol=1e-12)
    assert math.isclose(st["p_not_h_and_e"], 0.12, abs_tol=1e-12)
    assert math.isclose(st["p_e"], 0.29, abs_tol=1e-12)
    assert math.isclose(st["posterior"], 17.0 / 29.0, abs_tol=1e-15)
    post_odds = (0.20 / 0.80) * (0.85 / 0.15)
    assert math.isclose(post_odds / (1.0 + post_odds), st["posterior"], abs_tol=1e-15)
    return f"P(H|E)=17/29={st['posterior']:.6f} verified via area and odds form"


def verify_07_conformal() -> str:
    # Verify exact composed scene-space map (p2n -> exp(w) -> target) at key complex numbers
    ox, oy, _ = core.CONFORMAL_W_ORIGIN
    u_w = core.CONFORMAL_W_UNIT
    tx, ty, _ = core.CONFORMAL_OUT_ORIGIN
    s_out = core.CONFORMAL_OUT_SCALE

    # w = 0 -> exp(0) = 1.0
    p0 = core.scene_conformal_exp_point((ox, oy, 0.0))
    assert math.isclose((p0[0] - tx) / s_out, 1.0, abs_tol=1e-12)
    assert math.isclose((p0[1] - ty) / s_out, 0.0, abs_tol=1e-12)

    # w = i -> exp(i) = cos(1) + i sin(1)
    pi = core.scene_conformal_exp_point((ox, oy + u_w, 0.0))
    assert math.isclose((pi[0] - tx) / s_out, math.cos(1.0), abs_tol=1e-12)
    assert math.isclose((pi[1] - ty) / s_out, math.sin(1.0), abs_tol=1e-12)

    # Verify Cauchy-Riemann & 90-deg Jacobian orthogonality directly on scene-space composition
    h = 1e-6
    for wx in (-0.5, 0.0, 0.4):
        for wy in (-1.0, 0.2, 0.9):
            sx = ox + wx * u_w
            sy = oy + wy * u_w
            p_xp = core.scene_conformal_exp_point((sx + h, sy, 0.0))
            p_xm = core.scene_conformal_exp_point((sx - h, sy, 0.0))
            p_yp = core.scene_conformal_exp_point((sx, sy + h, 0.0))
            p_ym = core.scene_conformal_exp_point((sx, sy - h, 0.0))
            ux, vx = (p_xp[0] - p_xm[0]) / (2.0 * h), (p_xp[1] - p_xm[1]) / (2.0 * h)
            uy, vy = (p_yp[0] - p_ym[0]) / (2.0 * h), (p_yp[1] - p_ym[1]) / (2.0 * h)
            assert math.isclose(ux, vy, abs_tol=1e-6)
            assert math.isclose(uy, -vx, abs_tol=1e-6)
            assert abs(ux * uy + vx * vy) < 1e-6
    for iu in range(21):
        for iv in range(21):
            uu, vv = core.log_polar_uv(iu / 20.0, iv / 20.0)
            assert 0.0 < uu < 1.0 and 0.0 < vv < 1.0
    return "Scene-space w->exp(w) exact at 0 & i; composed CR & 90-deg orthogonality (<1e-6); UV in (0,1)^2"


def verify_08_pendulum() -> str:
    ts, ys = core.integrate_rk4(core.pendulum_ode, (2.2, 0.45), t_end=11.0, dt=0.01)
    energies = [core.pendulum_energy(th, om) for th, om in ys]
    max_inc = max(energies[i + 1] - energies[i] for i in range(len(energies) - 1))
    assert max_inc <= 1e-6, f"Non-dissipative jump: {max_inc}"
    num_dedt = (energies[101] - energies[99]) / (ts[101] - ts[99])
    exact_dedt = -core.PENDULUM_MU * (ys[100][1] ** 2)
    assert math.isclose(num_dedt, exact_dedt, abs_tol=1e-4)
    assert energies[-1] < 0.25 * energies[0]
    return f"E(0)={energies[0]:.3f} -> E(11)={energies[-1]:.3f}; dE/dt=-mu*w^2 verified (<1e-4)"


def verify_09_entropy() -> str:
    kraft = sum(2.0 ** (-ell) for ell in core.ENTROPY_LENGTHS)
    assert math.isclose(kraft, 1.0, abs_tol=1e-15)
    for i, c1 in enumerate(core.ENTROPY_CODES):
        for j, c2 in enumerate(core.ENTROPY_CODES):
            if i != j:
                assert not c2.startswith(c1)
    h = core.shannon_entropy()
    avg_l = core.expected_code_length()
    assert math.isclose(h, 1.75, abs_tol=1e-15)
    assert math.isclose(avg_l, 1.75, abs_tol=1e-15)
    assert math.isclose(sum(core.ENTROPY_PROBS), 1.0, abs_tol=1e-15)
    return f"Kraft={kraft:.1f}, prefix-free OK, H(P)=E[l]={h:.2f} bits (saves 0.25 vs 2-bit)"


def verify_10_pontryagin() -> str:
    x0_1, x0_2, u0 = core.pmp_state(0.0)
    assert math.isclose(x0_1, 2.0, abs_tol=1e-15) and math.isclose(x0_2, 0.0, abs_tol=1e-15) and u0 == -1.0
    xs_l = core.pmp_state(core.PMP_TS - 1e-12)[:2]
    xs_r = core.pmp_state(core.PMP_TS + 1e-12)[:2]
    for pt in (xs_l, xs_r):
        assert math.isclose(pt[0], 1.0, abs_tol=1e-10)
        assert math.isclose(pt[1], -math.sqrt(2.0), abs_tol=1e-10)
    assert math.isclose(xs_l[0], -0.5 * xs_l[1] * abs(xs_l[1]), abs_tol=1e-10)
    xt_1, xt_2, _ = core.pmp_state(core.PMP_T_STAR)
    assert abs(xt_1) < 1e-14 and abs(xt_2) < 1e-14

    for idx in range(100):
        t = core.PMP_T_STAR * idx / 99.0
        x1, x2, u_star = core.pmp_state(t)
        psi1, psi2 = core.pmp_adjoint(t)
        h_star = core.pmp_hamiltonian(x1, x2, psi1, psi2, u_star)
        assert abs(h_star) < 1e-13, f"Hamiltonian drift at t={t}: {h_star}"
        for u_alt in (-1.0, -0.5, 0.0, 0.5, 1.0):
            h_alt = core.pmp_hamiltonian(x1, x2, psi1, psi2, u_alt)
            assert h_star >= h_alt - 1e-13, f"PMP maximality violated at t={t}"
    return f"t_s=sqrt(2)={core.PMP_TS:.4f}, T*=2*sqrt(2)={core.PMP_T_STAR:.4f}, H(x*,psi*,u*)==0 & max_u H verified (<1e-13)"


def main() -> int:
    checks = [
        ("01_opt_silver_kkt", verify_01_optimization),
        ("02_ml_transformer_attention", verify_02_attention),
        ("03_3d_wgsl_sphere_field", verify_03_sphere_wgsl),
        ("04_linalg_determinant_area", verify_04_linalg),
        ("05_calculus_local_linearity_integral", verify_05_calculus),
        ("06_probability_bayes_area", verify_06_bayes),
        ("07_conformal_print_gallery_uv", verify_07_conformal),
        ("08_dynamics_phase_streamlines", verify_08_pendulum),
        ("09_infotheory_entropy_square", verify_09_entropy),
        ("10_optimal_control_pontryagin", verify_10_pontryagin),
    ]
    for name, fn in checks:
        detail = fn()
        print(f"PASS [{name}]: {detail}")
    print(f"ALL {len(checks)}/{len(checks)} MATH ORACLE CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
