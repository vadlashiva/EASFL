"""Synthetic half of Table VII from results_matched_rerun.json (released code); writes
../paper_iotj_revision/table7_rows.json with the new LaTeX rows and the numbers quoted in the text."""
import json, re, collections, io, contextlib
import numpy as np
from scipy.stats import wilcoxon
import sys as _s
_argv = _s.argv; _s.argv = [_argv[0]]
with contextlib.redirect_stdout(io.StringIO()):
    from summarize_matched import name, cond, boot_ci, holm
_s.argv = _argv

import sys
INTEL = 'intel' in sys.argv[1:]
new = json.load(open('results_matched_intel_rerun.json' if INTEL else 'results_matched_rerun.json'))
D = collections.defaultdict(dict)
for r in new:
    D[(cond(r)[0], name(r))][r['seed']] = r
COLS = ['clean', 'signflip', 'stealth', 'labelflip', 'gauss']
ORDER = ['Mean (FedAvg)', 'Coord. median', 'Trimmed mean', 'Krum', 'Support-aware median', 'EASFL (dense filter)', 'EASFL-M']
f1 = lambda r: r['final']['global']['f1']
cell = {(m, c): (np.mean([f1(r) for r in D[(c, m)].values()]), np.std([f1(r) for r in D[(c, m)].values()]), len(D[(c, m)]))
        for m in ORDER for c in COLS}
out = {'cells': {f'{m}|{c}': [round(v[0], 3), round(v[1], 3), v[2]] for (m, c), v in cell.items()}}
stats = {}
for c in COLS:
    rows = []
    for m in ORDER[:-1]:
        A, B = D[(c, 'EASFL-M')], D[(c, m)]
        s = sorted(set(A) & set(B)); d = np.array([f1(A[k]) - f1(B[k]) for k in s])
        p = wilcoxon(d).pvalue if np.any(d != 0) else 1.0
        rows.append((m, d.mean(), boot_ci(d), p))
    adj = holm([r[3] for r in rows])
    stats[c] = {m: dict(diff=round(mu, 3), ci=[round(ci[0], 3), round(ci[1], 3)], p=float(p), holm=float(pa))
                for (m, mu, ci, p), pa in zip(rows, adj)}
out['stats'] = stats
E = [r['energy'] for r in new]; Mb = [r['mbit'] for r in new]
out['mbit'] = round(float(np.mean(Mb)), 1); out['energy'] = round(float(np.mean(E)), 1)
json.dump(out, open('../paper_iotj_revision/table7_rows' + ('_intel' if INTEL else '') + '.json', 'w'), indent=1)
for c in COLS:
    print('--', c)
    for m in ORDER:
        v = cell[(m, c)]
        print(f'   {m:24s} {v[0]:.3f}±{v[1]:.3f} n={v[2]}', stats[c].get(m, ''))
print('Mbit', out['mbit'], 'E', out['energy'])
