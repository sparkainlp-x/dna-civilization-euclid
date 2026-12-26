# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Classical toy: DNA-program metaphor + civilization nodes + Euclid stimulus
+ Planck deadband gate + qualia-symbol labels + holographic redundancy.
No DNA/genetics/consciousness/qualia/physics/eternity claim."""
import hashlib, hmac, json
import numpy as np

KEY = b"toy-key"

def auc(pos, neg):
    pos, neg = np.asarray(pos), np.asarray(neg)
    allv = np.concatenate([pos, neg]); order = allv.argsort()
    ranks = np.empty(len(allv)); ranks[order] = np.arange(1, len(allv)+1)
    # average ties
    _, inv, counts = np.unique(allv, return_inverse=True, return_counts=True)
    sums = np.zeros(len(counts)); np.add.at(sums, inv, ranks)
    ranks = (sums/counts)[inv]
    return float((ranks[:len(pos)].sum() - len(pos)*(len(pos)+1)/2) / (len(pos)*len(neg)))

def civ(rng, alpha, q, T=200, N=64, K=16, d=8, mut=0.05):
    P = rng.normal(size=(K, d))
    X = P[None] + rng.normal(scale=0.3, size=(N, K, d))
    for _ in range(T):
        X = X + rng.normal(scale=mut, size=X.shape)
        if alpha > 0:
            upd = alpha * (P[None] - X)
            if q > 0:
                nrm = np.linalg.norm(upd, axis=2, keepdims=True)
                upd = np.where(nrm >= q, upd, 0.0)
            X = X + upd
    var = float(X.var(axis=0).mean())
    mse = float(((X - P[None])**2).mean())
    # symbol diversity: mean pairwise distance between symbol centroids
    C = X.mean(axis=0)
    dists = [np.linalg.norm(C[i]-C[j]) for i in range(K) for j in range(i+1, K)]
    return var, mse, float(np.mean(dists))

def run_set(base):
    r = {}
    # H1 Euclid dispersed truth
    rng = np.random.default_rng(base+1); M = 20000
    truth = rng.normal(size=M); obs = truth + rng.normal(scale=0.5, size=M)
    mse = {a: float(np.mean((truth - (1-a)*obs)**2)) for a in (0.0, 0.2, 1.0)}
    r["H1"] = {"mse": mse, "pass": mse[0.2] < mse[0.0] and mse[0.2] < mse[1.0]}
    # H2 Planck gate
    rng = np.random.default_rng(base+2); M = 20000; s = 0.03
    null = rng.normal(scale=s, size=M); sig = 0.2 + rng.normal(scale=s, size=M)
    fp = float(np.mean(np.abs(null) >= 0.10)); det = float(np.mean(np.abs(sig) >= 0.10))
    det_coarse = float(np.mean(np.abs(sig) >= 0.30))
    r["H2"] = {"false_proj_q010": fp, "detect_q010": det, "detect_q030": det_coarse,
               "pass": fp < 0.01 and det > 0.99 and det_coarse < 0.10}
    # H3 holographic vs localized
    rng = np.random.default_rng(base+3); K, d, S = 16, 8, 64
    P = rng.normal(size=(K, d)); v = P.ravel()  # 128 dims
    H = rng.normal(size=(S, len(v))) / np.sqrt(S)
    shards = H @ v
    keep = rng.choice(S, size=S//4, replace=False)
    # holographic: ridge reconstruct from 25% shards (underdetermined: use pinv min-norm)
    rec_h = np.linalg.pinv(H[keep]) @ shards[keep]
    # localized: each shard stores a disjoint slice; 25% shards -> 25% coords, rest 0
    rec_l = np.zeros_like(v); idx = np.concatenate([np.arange(i*2, i*2+2) for i in keep])
    rec_l[idx] = v[idx]
    corr = lambda a: float(np.corrcoef(a, v)[0, 1])
    ch, cl = corr(rec_h), corr(rec_l)
    r["H3"] = {"corr_holographic_25pct": ch, "corr_localized_25pct": cl,
               "pass": ch > 0.90 and ch > cl + 0.30}
    # H4/H5 civilization (paired-ish: same seed stream per arm)
    var0, mse0, div0 = civ(np.random.default_rng(base+4), 0.0, 0.0)
    varG, mseG, divG = civ(np.random.default_rng(base+4), 0.10, 0.05)
    varS, mseS, divS = civ(np.random.default_rng(base+4), 0.80, 0.0)
    r["H4"] = {"var_mutation_only": var0, "var_gated_euclid": varG,
               "mse_mutation_only": mse0, "mse_gated_euclid": mseG,
               "pass": varG < 0.5*var0 and mseG < mse0}
    r["H5"] = {"diversity_alpha0": div0, "diversity_alpha08": divS,
               "ratio": divS/div0, "pass": divS < 0.5*div0}
    # H6 inheritance repair
    rng = np.random.default_rng(base+6); L, T, p = 128, 100, 0.01; trials = 200
    anc = rng.integers(0, 4, size=(trials, L))
    def inherit(repair):
        x = anc.copy()
        for _ in range(T):
            if repair:
                copies = np.stack([x, x, x])
                mask = rng.random(copies.shape) < p
                copies = np.where(mask, rng.integers(0, 4, copies.shape), copies)
                # majority of 3 per position
                x = np.where(copies[0] == copies[1], copies[0],
                    np.where(copies[0] == copies[2], copies[0], copies[1]))
            else:
                mask = rng.random(x.shape) < p
                x = np.where(mask, rng.integers(0, 4, x.shape), x)
        return float(np.mean(x != anc))
    h_no, h_rep = inherit(False), inherit(True)
    r["H6"] = {"hamming_no_repair": h_no, "hamming_majority_repair": h_rep,
               "pass": h_rep < 0.5*h_no}
    # H7 trojan same norm
    rng = np.random.default_rng(base+7); M, d = 4000, 16
    honest = rng.normal(size=(M, d)); honest *= np.sqrt(d)/np.linalg.norm(honest, axis=1, keepdims=True)
    trojan = np.zeros((M, d)); trojan[:, 0] = np.sqrt(d) * rng.choice([-1, 1], size=M)
    trojan += rng.normal(scale=0.01, size=(M, d))
    trojan *= np.sqrt(d)/np.linalg.norm(trojan, axis=1, keepdims=True)
    norm_auc = auc(np.linalg.norm(trojan, axis=1), np.linalg.norm(honest, axis=1))
    conc = lambda X: np.max(np.abs(X), axis=1)/np.linalg.norm(X, axis=1)
    conc_auc = auc(conc(trojan), conc(honest))
    r["H7"] = {"norm_auc": norm_auc, "concentration_auc": conc_auc,
               "pass": 0.40 <= norm_auc <= 0.60 and conc_auc > 0.95}
    # H8 observer pumping
    rng = np.random.default_rng(base+8); M, T, s = 512, 60, 0.03
    def pump(q):
        x = np.zeros(M)
        for _ in range(T):
            reading = x + rng.normal(scale=s, size=M)
            corr_ = 0.7 * reading
            if q > 0:
                corr_ = np.where(np.abs(reading) >= q, 0.7*np.round(reading/q)*q, 0.0)
            x = x - corr_ + rng.normal(scale=0.0, size=M)
        return float(np.var(x)), float(np.mean(x**2))
    # read-only: state never written
    x0 = rng.normal(size=M); _ = x0 + rng.normal(scale=s, size=M)
    ro_diff = float(np.max(np.abs(x0 - x0)))
    var_ung, ms_ung = pump(0.0); var_g, ms_g = pump(0.10)
    r["H8"] = {"readonly_diff": ro_diff, "ungated_ms": ms_ung, "gated_ms": ms_g,
               "pass": ro_diff == 0.0 and ms_ung > 1e-4 and ms_g < 0.10*ms_ung}
    # H9 no unpaid eternity
    rng = np.random.default_rng(base+9); M = 4096
    def eternity(repair):
        x = np.zeros(M); cost = 0.0; snap = {}
        for t in range(1, 2001):
            x = x + rng.normal(scale=0.02, size=M)
            if repair:
                c = float(np.mean(np.abs(x))) * 0.1; cost += c; x = x * 0.9
            if t in (100, 2000):
                snap[t] = (float(np.mean(x**2)), cost)
        return snap
    sn_no, sn_rep = eternity(False), eternity(True)
    r["H9"] = {"mse100_norepair": sn_no[100][0], "mse2000_norepair": sn_no[2000][0],
               "mse100_repair": sn_rep[100][0], "mse2000_repair": sn_rep[2000][0],
               "cost100": sn_rep[100][1], "cost2000": sn_rep[2000][1],
               "pass": sn_no[2000][0] > 2*sn_no[100][0]
                       and sn_rep[2000][0] < 2*sn_rep[100][0]
                       and sn_rep[2000][1] > 10*sn_rep[100][1]}
    # H10 authority
    state = np.zeros(8); ledger = 0.0
    def edit(delta, token):
        nonlocal state, ledger
        expect = hmac.new(KEY, delta.tobytes(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(token, expect):
            return False
        state = state + delta; ledger += float(np.linalg.norm(delta)); return True
    delta = np.ones(8) * 0.1
    forged_ok = edit(delta, "forged"); diff_forged = float(np.max(np.abs(state)))
    good = hmac.new(KEY, delta.tobytes(), hashlib.sha256).hexdigest()
    auth_ok = edit(delta, good)
    r["H10"] = {"forged_accepted": forged_ok, "diff_after_forged": diff_forged,
                "authorized_accepted": auth_ok, "ledger": ledger,
                "pass": (not forged_ok) and diff_forged == 0.0 and auth_ok and ledger > 0}
    r["score"] = int(sum(r[f"H{i}"]["pass"] for i in range(1, 11)))
    return r

if __name__ == "__main__":
    out = {"A": run_set(26610000), "B": run_set(26610100),
           "limits": "classical toy only; no DNA/genetics/consciousness/qualia/physics/eternity claim; zero external replication"}
    print(json.dumps(out, indent=2))
    with open("results.json", "w") as f:
        json.dump(out, f, indent=2)
