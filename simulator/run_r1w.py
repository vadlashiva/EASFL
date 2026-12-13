"""IoT-79393-2026 R1-2: sensitivity of lifetime to the CH-score weights (energy, distance, degree).
Lifetime runs (no learning), EASFL energy accounting, seeds 1-20. -> results_r1w.json"""
import json, sys, time
import numpy as np
from multiprocessing import Pool
import sim as S
from run_quick import lifetime

W = [(0.5, 0.3, 0.2), (1.0, 0.0, 0.0), (0.7, 0.2, 0.1), (0.4, 0.4, 0.2), (0.34, 0.33, 0.33),
     (0.3, 0.5, 0.2), (0.0, 1.0, 0.0)]


def run(a):
    w, seed = a
    orig = S.Sim.ea_select_ch

    def ea(self, al, w=w):
        idx = np.where(al)[0]
        k = max(1, int(round(S.P_CH * len(idx))))
        e = self.E[idx] / self.E[idx].max()
        d = self.dBS[idx]; dn = 1 - (d - d.min()) / (d.max() - d.min() + 1e-9)
        g = self.deg[idx] / max(self.deg[idx].max(), 1)
        score = (w[0] * e + w[1] * dn + w[2] * g) * (self.ban_until[idx] <= self.r)
        chosen = []
        for j in idx[np.argsort(-score)]:
            if all(self.D[j, c] >= 20 for c in chosen):
                chosen.append(j)
            if len(chosen) == k:
                break
        return np.array(chosen, int)
    S.Sim.ea_select_ch = ea
    r = lifetime('EASFL', seed)
    S.Sim.ea_select_ch = orig
    return dict(w=list(w), seed=seed, fnd=r['fnd'], hnd=r['hnd'], lnd=r['lnd'], e200=float(r['e200']))


if __name__ == '__main__':
    J = [(w, s) for s in range(1, 21) for w in W]
    t = time.time()
    with Pool(1) as p:
        out = list(p.imap_unordered(run, J))
    json.dump(out, open('results_r1w.json', 'w'))
    print('done', round(time.time() - t), 's')
