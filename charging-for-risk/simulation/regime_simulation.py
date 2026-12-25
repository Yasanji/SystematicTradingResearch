"""Charging rules compared (Section 7 of "Charging for Risk").

Ten pods choose their loading on a crowded trade under limited liability, with
jumps, stop-outs and fire sales. Four charging rules, each recovering the
platform's full cost (expected shortfall plus cost of capital on 99% ES), are
compared with the planner's choice.

Run:  python regime_simulation.py            (writes regime_comparison.csv)
      python regime_simulation.py --eta 0    (mechanism check, no fire sales)
"""
import argparse
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--eta", type=float, default=0.10)
ap.add_argument("--out", default=None)
args = ap.parse_args()

P = dict(N=10, S=40000, seed=7, sigF=0.06, jump=0.15, pj=0.05, sige=0.05,
         phi=0.12, c=0.06, a_lo=0.06, a_hi=0.12, eta=args.eta, kappa=0.10,
         alpha=0.99, bmax=3.0)
N, S = P["N"], P["S"]
rng = np.random.default_rng(P["seed"])
Z = rng.standard_normal(S)
jmp = rng.random(S) < P["pj"]
J = np.where(jmp, -P["jump"], 0.0)
X = P["sigF"] * Z + J + P["pj"] * P["jump"]          # crowded-trade shock, mean zero
E = rng.standard_normal((N, S)) * P["sige"]          # idiosyncratic risk
a = np.linspace(P["a_lo"], P["a_hi"], N)             # skill
m = int(np.ceil((1 - P["alpha"]) * S))               # tail size for 99% ES

# Only scenarios in which some pod could be stopped out matter for shortfalls
Gf = np.round(np.arange(0, P["bmax"] + 1e-9, 0.05), 2)
pre_min = np.full(S, np.inf)
for i in range(N):
    for b in Gf:
        pre_min = np.minimum(pre_min, a[i] * b - 0.5 * P["c"] * b**2 + b * X + E[i])
sub = np.where(pre_min < -P["phi"])[0]
Xs, Es, Jsub = X[sub], E[:, sub], jmp[sub]
meanX, meanE = X.mean(), E.mean(axis=1)


def evaluate(b):
    """Outcomes for K candidate loading profiles b (K x N)."""
    b = np.atleast_2d(b).astype(float)
    K = b.shape[0]
    pre = (a * b - 0.5 * P["c"] * b**2)[:, :, None] + Es[None] + b[:, :, None] * Xs[None, None, :]
    imp = np.zeros((K, len(sub)))
    for _ in range(30):                               # fire-sale cascade
        R = pre - b[:, :, None] * imp[:, None, :]
        new = P["eta"] * (b[:, :, None] * (R < -P["phi"])).sum(1) / N
        if np.array_equal(new, imp):
            break
        imp = new
    R = pre - b[:, :, None] * imp[:, None, :]
    Sh = np.maximum(-R - P["phi"], 0.0)               # platform shortfall per pod
    L = Sh.sum(1)
    order = np.argpartition(-L, m - 1, axis=1)[:, :m]
    ES = np.take_along_axis(L, order, 1).sum(1) / m
    contrib = np.take_along_axis(Sh, np.repeat(order[:, None, :], N, 1), 2).sum(2) / m
    ESs = -np.partition(-Sh, m - 1, axis=2)[:, :, :m].sum(2) / m
    ER = (a * b - 0.5 * P["c"] * b**2) + b * meanX + meanE - b * imp.sum(1)[:, None] / S
    return dict(ER=ER, ES=ES, EL=L.sum(1) / S, contrib=contrib, ESh=Sh.sum(2) / S,
                ESs=ESs, imp=imp, R=R)


def charges(ev, regime, b, tau=0.0):
    T = ev["EL"] + P["kappa"] * ev["ES"]              # platform's full cost
    if regime == "flat":
        return np.repeat((T / N)[:, None], N, 1)
    if regime == "standalone":
        w = ev["ESh"] + P["kappa"] * ev["ESs"]
        return T[:, None] * w / w.sum(1, keepdims=True)
    pi = ev["ESh"] + P["kappa"] * ev["contrib"]      # Euler contribution charge
    if regime == "surcharge":
        pi = pi + tau * b * b.sum(1, keepdims=True) / N   # rebate is lump sum
    return pi


def objective(cand, i, regime, tau):
    ev = evaluate(cand)
    if regime == "planner":
        return ev["ER"].sum(1) - P["kappa"] * ev["ES"]
    pi = charges(ev, regime, cand, tau)
    return ev["ER"][:, i] + ev["ESh"][:, i] - pi[:, i]   # E[max(R,-phi)] - charge


def best_response(bvec, i, regime, tau):
    g1 = np.arange(0, P["bmax"] + 1e-9, 0.25)
    c = np.repeat(bvec[None], len(g1), 0); c[:, i] = g1
    b1 = g1[np.argmax(objective(c, i, regime, tau))]
    g2 = np.round(np.arange(max(0, b1 - 0.25), min(P["bmax"], b1 + 0.25) + 1e-9, 0.05), 2)
    c = np.repeat(bvec[None], len(g2), 0); c[:, i] = g2
    return g2[np.argmax(objective(c, i, regime, tau))]


def solve(regime, tau=0.0, b0=None, iters=30):
    b = np.ones(N) if b0 is None else b0.copy()
    hist = []
    for it in range(iters):
        old = b.copy()
        for i in range(N):
            b[i] = best_response(b, i, regime, tau)
        hist.append(b.copy())
        if np.max(np.abs(b - old)) < 1e-9:
            return b, it + 1, 0.0
    H = np.array(hist[-6:])                           # report mean of a cycle
    return H.mean(0), iters, float(np.max(H.max(0) - H.min(0)))


def summarise(b, regime, tau=0.0):
    ev = evaluate(b[None])
    R = ev["R"][0]
    jR = R[:, Jsub]
    return dict(regime=regime, tau=tau, mean_loading=b.mean(),
                loading_least_skilled=b[0], loading_most_skilled=b[-1],
                platform_ES99=ev["ES"][0], platform_expected_loss=ev["EL"][0],
                stopout_share_in_jump=(jR < -P["phi"]).mean(),
                firesale_impact_in_jump=ev["imp"][0][Jsub].mean(),
                expected_excess_return=ev["ER"][0].mean(),
                joint_surplus=(ev["ER"].sum(1)[0] - P["kappa"] * ev["ES"][0]) / N)


rows, res = [], {}
for r in ["flat", "standalone", "contribution", "planner"]:
    b, it, spread = solve(r)
    res[r] = b
    rows.append(summarise(b, r) | dict(iters=it, cycle_spread=spread))
if P["eta"] > 0:
    for tau in [0.02, 0.04, 0.06, 0.08]:
        b, it, spread = solve("surcharge", tau, b0=res["contribution"])
        rows.append(summarise(b, "surcharge", tau) | dict(iters=it, cycle_spread=spread))
df = pd.DataFrame(rows)
out = args.out or ("regime_comparison.csv" if P["eta"] > 0 else "regime_comparison_no_firesale.csv")
df.to_csv(out, index=False)
print(df.round(4).to_string())
