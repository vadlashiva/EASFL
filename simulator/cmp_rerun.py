import json, collections
from summarize_matched import name, cond
old = json.load(open('results_matched.json')); new = json.load(open('results_matched_rerun.json'))
key = lambda r: (cond(r), name(r), r['seed'])
O = {key(r): r['final']['global']['f1'] for r in old}
diff = collections.Counter(); tot = collections.Counter()
for r in new:
    k = key(r); tot[k[:2]] += 1
    if abs(O[k] - r['final']['global']['f1']) > 1e-9:
        diff[k[:2]] += 1
print('cells with any differing seed:', {f'{c[0][0]}|{c[1]}': f'{diff[c]}/{tot[c]}' for c in tot if diff[c]})
print('identical cells:', sum(1 for c in tot if not diff[c]), 'of', len(tot))
