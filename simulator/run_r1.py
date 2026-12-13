"""IoT-79393-2026 (major revision R1): experiments requested by Reviewer 1.

A  (R1-3) compression sweep: top-k ratio, bit width and error feedback; global F1, recall per
          fault family and on locally rare fault families, residual norm, traffic and energy.
B  (R1-12) end-to-end quantization: CH->BS aggregates quantized to 8 bits and the broadcast to
          16-bit floats inside the learning loop (the main results charge these bits but train
          with full-precision aggregates).
C  (R1-5) false quarantine of honest nodes under non-IID data (alpha sweep), under sign-flip
          attackers and under coordinate-targeting colluders (who try to steer the reference).
D  (R1-9) ablation of every component, clean and under 20% scaled sign flip.

All runs: synthetic workload, 100 nodes, 200 rounds, seeds 1-20, EASFL-M unless stated.
Usage: python run_r1.py [A] [B] [C] [D]  -> results_r1.json (resumable)
"""
import json, os, sys, time, warnings
import numpy as np
from multiprocessing import Pool
warnings.filterwarnings('ignore')

OUT = 'results_r1.json'
SEEDS = range(1, 21)


def make_sim_class():
    import sim as S
    from common import build_dataset, metrics, predict_proba, N_PARAM, IDX_BITS

    class SimR1(S.Sim):
        def __init__(self, *a, k_ratio=0.10, bits=8, ef=True, quant_path=False, **kw):
            super().__init__(*a, **kw)
            self.k = N_PARAM if k_ratio >= 1 else int(np.ceil(k_ratio * N_PARAM))
            self.qmax = 2 ** (bits - 1) - 1
            self.ef = ef
            self.quant_path = quant_path
            self.master = self.w.copy() if self.learn else None
            self.res_ratio = []          # ||r_i|| / ||Delta_i|| after each compressed upload
            self.q_honest = 0; self.q_mal = 0
            self.ever_q = np.zeros(S.N_NODES, bool)

        def local_update(self, i):
            if not self.cmp or self.attack in ('coordtarget', 'coordtarget_adapt') and self.mal[i]:
                return super().local_update(i)
            self.cmp = False
            u = super().local_update(i)        # honest update or attack, uncompressed
            self.cmp = True
            v = u + (self.resid[i] if self.ef else 0.0)
            if self.k >= N_PARAM:
                kk = np.arange(N_PARAM)
            else:
                kk = np.argpartition(-np.abs(v), self.k)[:self.k]
            q = np.zeros_like(v)
            sc = np.abs(v[kk]).max() / self.qmax + 1e-12
            q[kk] = np.round(v[kk] / sc) * sc
            if self.ef:
                self.resid[i] = v - q
                self.res_ratio.append(np.linalg.norm(self.resid[i]) / (np.linalg.norm(u) + 1e-12))
            return q

        def cluster_aggregate(self, c, recv):
            a = super().cluster_aggregate(c, recv)
            if self.quant_path:
                sc = np.abs(a).max() / 127 + 1e-12
                a = np.round(a / sc) * sc       # dense 8-bit CH->BS aggregate
            return a

        def step(self):
            if self.learn and self.quant_path:
                w16 = self.w.copy()
                ok = super().step()
                self.master = self.master + (self.w - w16)     # BS keeps full precision
                self.w = self.master.astype(np.float16).astype(float)   # nodes receive 16-bit
            else:
                ok = super().step()
            q = self.ban_until > self.r
            self.q_honest += int((q & ~self.mal & (self.E > 0)).sum())
            self.q_mal += int((q & self.mal & (self.E > 0)).sum())
            self.ever_q |= q & ~self.mal
            return ok

    return SimR1


def bits_up(k_ratio, bits):
    from common import N_PARAM, IDX_BITS
    if k_ratio >= 1:
        return N_PARAM * bits + 32
    k = int(np.ceil(k_ratio * N_PARAM))
    return k * (bits + IDX_BITS) + 32


def run(args):
    import sim as S
    import common as C
    exp, seed, kw, gen = args
    kw = dict(kw)
    k_ratio = kw.get('k_ratio', 0.10); bits = kw.get('bits', 8)
    S.BITS_TOPK8 = bits_up(k_ratio, bits)          # charged per member upload
    SimR1 = make_sim_class()
    kinds = []
    prof, tr, te = C.build_dataset(seed, kinds=kinds, **gen)
    s = SimR1(kw.pop('scheme', 'EASFL'), seed, learn=True, data=(prof, tr, te), **kw)
    for _ in range(200):
        s.step()
    g = s.evaluate(); p = s.evaluate('ft+thr'); net = s.evaluate('ft+thr', alive_only=True)
    # recall per fault family and on locally rare families (share < 10% of that node's mix)
    X = np.concatenate([x for x, _ in te]); y = np.concatenate([t for _, t in te])
    kk = np.concatenate(kinds)
    node = np.concatenate([np.full(len(t), i) for i, (_, t) in enumerate(te)])
    yh = C.predict_proba(s.w, X) >= 0.5
    rec = {}
    for f, name in enumerate(['spike', 'stuck', 'drift', 'burst']):
        m = kk == f
        rec[name] = float(yh[m].mean()) if m.any() else None
    mix = np.array([pp['mix'] for pp in prof])
    share = mix[node, np.maximum(kk, 0)]
    rare = (y == 1) & (share < 0.10); common_ = (y == 1) & (share >= 0.10)
    rec['rare'] = float(yh[rare].mean()) if rare.any() else None
    rec['common'] = float(yh[common_].mean()) if common_.any() else None
    rec['n_rare'] = int(rare.sum())
    used = float(s.E0.sum() - np.clip(s.E, 0, None).sum())
    return dict(exp=exp, seed=seed, kw=args[2], gen=gen,
                f1=g['f1'], auc=g['auc'], fpr=g['fpr'], f1p=p['f1'], f1net=net['f1'],
                rec=rec, mbit=s.bits_up / 1e6, energy=used, alive=int((s.E > 0).sum()),
                res_ratio=float(np.mean(s.res_ratio)) if s.res_ratio else None,
                res_ratio_last=float(np.mean(s.res_ratio[-200:])) if s.res_ratio else None,
                q_honest=s.q_honest, q_mal=s.q_mal, ever_q=int(s.ever_q.sum()))


M = dict(mcos=True)


def jobs(which):
    J = []
    for seed in SEEDS:
        if 'A' in which:
            for kw in [dict(k_ratio=0.05), dict(k_ratio=0.10), dict(k_ratio=0.20), dict(k_ratio=1.0),
                       dict(bits=4), dict(bits=16), dict(ef=False)]:
                J.append(('A', seed, dict(M, **kw), {}))
        if 'B' in which:
            for att in [{}, dict(mal_frac=0.2, attack='signflip')]:
                J.append(('B', seed, dict(M, quant_path=True, **att), {}))
                J.append(('B', seed, dict(M, **att), {}))
        if 'C' in which:
            for a in (0.1, 0.5, 10.0):
                for mc in (False, True):
                    J.append(('C', seed, dict(mcos=mc), dict(alpha=a)))
            for mc in (False, True):
                J.append(('C', seed, dict(mcos=mc, mal_frac=0.2, attack='signflip'), {}))
            for st in (False, True):
                J.append(('C', seed, dict(M, mal_frac=0.2, attack='coordtarget', sup_test=st), {}))
        if 'D' in which:
            for att in [{}, dict(mal_frac=0.2, attack='signflip')]:
                for v in [dict(), dict(psel=False), dict(compress=False), dict(ea_ch=False),
                          dict(robust=False), dict(mcos=False)]:
                    kw = dict(M, **v, **att)
                    if v.get('mcos') is False:
                        kw['mcos'] = False
                    J.append(('D', seed, kw, {}))
    return J


def tag(a):
    return json.dumps([a[0], a[1], a[2], a[3]], sort_keys=True)


if __name__ == '__main__':
    which = ''.join(sys.argv[1:]) or 'ABCD'
    out = json.load(open(OUT)) if os.path.exists(OUT) else []
    done = {tag((r['exp'], r['seed'], r['kw'], r['gen'])) for r in out}
    todo = [j for j in jobs(which) if tag(j) not in done]
    print(len(todo), 'jobs', flush=True)
    t = time.time()
    with Pool(2) as p:
        for k, r in enumerate(p.imap_unordered(run, todo, chunksize=1)):
            out.append(r)
            if k % 10 == 0 or k == len(todo) - 1:
                json.dump(out, open(OUT, 'w'), default=float)
                print(k + 1, '/', len(todo), round(time.time() - t), 's', flush=True)
