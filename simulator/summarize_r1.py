"""Summarize the R1 experiments into ../paper_iotj_revision/r1_numbers.json and print tables."""
import json, warnings
import numpy as np
from collections import defaultdict
warnings.filterwarnings('ignore')
import common as C
import sim as S
from common import tx_energy, rx_energy

R = json.load(open('results_r1.json'))
W = json.load(open('results_r1w.json'))
N = {}
f3 = lambda x: f'{x:.3f}'
f2 = lambda x: f'{x:.2f}'
f1 = lambda x: f'{x:.1f}'


def grp(exp, cond):
    return [r for r in R if r['exp'] == exp and cond(r['kw'], r['gen'])]


def mean(rs, k):
    v = [r[k] for r in rs if r[k] is not None]
    return float(np.mean(v)) if v else float('nan')


def seeds(rs):
    return sorted(r['seed'] for r in rs)

# ---------------- per-role energy (Section III-A) ----------------
bup = C.BITS_TOPK8 + C.HEADER; bdn = C.BITS_F16 + C.HEADER; bch = C.BITS_Q8 + C.HEADER; bfp = C.BITS_F32 + C.HEADER
k = 10; dmc = 12.0; dcbs = 125.0; n = 10
tr = 150 * C.E_SAMPLE_EPOCH
ctrl = rx_energy(C.CTRL * k) + tx_energy(C.CTRL, dmc)
up = tx_energy(bup, dmc); dn = rx_energy(bdn)
N.update(e_train=f2(tr * 1e3), e_up=f2(up * 1e3), e_dn=f2(dn * 1e3), e_ctrl=f2(ctrl * 1e3),
         e_part=f2((ctrl + tr + up + dn) * 1e3),
         e_part_fp=f2((ctrl + tr + tx_energy(bfp, dmc) + rx_energy(bfp)) * 1e3))
ch = tx_energy(C.CTRL, 30) + (n - 1) * rx_energy(C.CTRL) + 5 * (rx_energy(bup) + C.E_DA * bup) + tx_energy(bch, dcbs) + dn + tr
chfp = tx_energy(C.CTRL, 30) + (n - 1) * rx_energy(C.CTRL) + (n - 1) * (rx_energy(bfp) + C.E_DA * bfp) + tx_energy(bfp, dcbs) + rx_energy(bfp) + tr
N.update(e_ch=f2(ch * 1e3), e_ch_fp=f1(chfp * 1e3))

# ---------------- member-CH distances -> variation of participation cost; support statistics ------
s = S.Sim('EASFL', 1)
dists = []
orig_D = None
for _ in range(200):
    al = s.alive(); chs = s.ea_select_ch(al)
    mem = np.setdiff1d(np.where(al)[0], chs)
    dists += list(s.D[np.ix_(mem, chs)].min(1))
    s.step()
d95 = float(np.percentile(dists, 95))
dl = tr + tx_energy(bup, 0.0); dh = tr + tx_energy(bup, d95)
N['dvar'] = f'{np.ceil(100 * (dh - dl) / dl):.0f}'
N['d95'] = f1(d95)

data = C.build_dataset(1)
s = S.Sim('EASFL', 1, learn=True, data=data, mcos=True)
fr = []
orig = S.Sim.cluster_aggregate


def hook(self, c, recv):
    ups = np.array([self.local_update(i) for i in recv])
    if len(ups) >= 3:
        M = ups != 0; cj = M.sum(0)
        for m in M:
            if m.any():
                fr.append(float((cj[m] < len(ups) / 2).mean()))
    self._last_up = {i: u for i, u in zip(recv, ups)}
    # continue with the normal aggregation on the same updates
    nrm = np.linalg.norm(ups, axis=1); med = np.median(nrm) + 1e-12
    bad = nrm > 3 * med
    if len(ups) >= 3:
        with np.errstate(all='ignore'):
            ref = np.nan_to_num(np.nanmedian(np.where(M, ups, np.nan), 0))
        Rf = np.where(M, ref[None, :], 0.0)
        cos = (ups * Rf).sum(1) / (nrm * np.linalg.norm(Rf, axis=1) + 1e-12)
        bad = bad | (cos < 0)
    for i, f in zip(recv, bad):
        self.flags[i] = 0.7 * self.flags[i] + (1 if f else 0)
        if self.flags[i] > 1.5:
            self.ban_until[i] = self.r + 20
    ups = ups[~bad] if (~bad).any() else ups
    return S.masked_trimmed_mean(ups, 0.2)
S.Sim.cluster_aggregate = hook
for _ in range(200):
    s.step()
S.Sim.cluster_aggregate = orig
N['frac_minor'] = f'{100 * np.mean(fr):.0f}'

# ---------------- CH-weight sweep -----------------------------------------------------------------
dw = defaultdict(list)
for r in W:
    dw[tuple(r['w'])].append(r)
mw = {w: {k: np.mean([x[k] for x in v]) for k in ('fnd', 'hnd', 'lnd', 'e200')} for w, v in dw.items()}
dom = [w for w in mw if w[0] >= 0.4]
N['w_fnd_lo'] = f'{min(mw[w]["fnd"] for w in dom):.0f}'; N['w_fnd_hi'] = f'{max(mw[w]["fnd"] for w in dom):.0f}'
N['w_fnd_eq'] = f'{mw[(0.34, 0.33, 0.33)]["fnd"]:.0f}'; N['w_fnd_d'] = f'{mw[(0.0, 1.0, 0.0)]["fnd"]:.0f}'
nd = [w for w in mw if w != (0.0, 1.0, 0.0)]
N['w_hnd_lo'] = f'{min(mw[w]["hnd"] for w in nd):.0f}'; N['w_hnd_hi'] = f'{max(mw[w]["hnd"] for w in nd):.0f}'
wrows = []
for w in [(1.0, 0.0, 0.0), (0.7, 0.2, 0.1), (0.5, 0.3, 0.2), (0.4, 0.4, 0.2), (0.34, 0.33, 0.33), (0.3, 0.5, 0.2), (0.0, 1.0, 0.0)]:
    m = mw[w]
    wrows.append(f'({w[0]:.2f}, {w[1]:.2f}, {w[2]:.2f}) & {m["fnd"]:.0f} & {m["hnd"]:.0f} & {m["lnd"]:.0f} & {m["e200"]:.1f}\\\\')
open('../paper_iotj_revision/supp_weights_rows.tex', 'w').write('\n'.join(wrows))

# ---------------- A: compression ------------------------------------------------------------------
def A(**kw):
    def c(k_, g):
        if k_.get('scheme', 'EASFL') != 'EASFL' or g:
            return False
        ref = dict(k_ratio=0.10, bits=8, ef=True)
        for key in ('k_ratio', 'bits', 'ef'):
            if k_.get(key, ref[key]) != kw.get(key, ref[key]):
                return False
        return True
    return grp('A', c)
import run_r1
rows = []
cfgs = [('Top-5\\%, 8-bit, EF', dict(k_ratio=0.05)), ('\\textbf{Top-10\\%, 8-bit, EF}', dict()),
        ('Top-20\\%, 8-bit, EF', dict(k_ratio=0.20)), ('Dense, 8-bit', dict(k_ratio=1.0)),
        ('Top-10\\%, 4-bit, EF', dict(bits=4)), ('Top-10\\%, 16-bit, EF', dict(bits=16)),
        ('Top-10\\%, 8-bit, no EF', dict(ef=False))]
famloss = []
base = A()
fams = ['spike', 'stuck', 'drift', 'burst']
famrec = lambda rs, f: np.mean([r['rec'][f] for r in rs if r['rec'][f] is not None])
for name, kw in cfgs:
    rs = A(**kw)
    if not rs:
        continue
    minfam = min(famrec(rs, f) for f in fams)
    bits = run_r1.bits_up(kw.get('k_ratio', 0.10), kw.get('bits', 8))
    rows.append(f'{name} & {bits:,} & {f3(mean(rs, "f1"))} & {f2(np.mean([r["rec"]["rare"] for r in rs]))} & {f2(minfam)} & {f1(mean(rs, "mbit"))} & {f1(mean(rs, "energy"))}\\\\'.replace(',', '{,}'))
    print('A', name, len(rs), f3(mean(rs, 'f1')), {f: f2(famrec(rs, f)) for f in fams}, 'rare', f2(np.mean([r['rec']['rare'] for r in rs])),
          'common', f2(np.mean([r['rec']['common'] for r in rs])), mean(rs, 'mbit'), mean(rs, 'energy'), 'res', mean(rs, 'res_ratio'))
N['comp_rows'] = '\n'.join(rows)
frows = []
for name, kw in cfgs:
    rs = A(**kw)
    if rs:
        frows.append(name + ' & ' + ' & '.join(f2(famrec(rs, f)) for f in fams) + f' & {f2(np.mean([r["rec"]["rare"] for r in rs]))} & {f2(np.mean([r["rec"]["common"] for r in rs]))}\\\\')
N['fam_rows'] = '\n'.join(frows)
dense = A(k_ratio=1.0); noef = A(ef=False)
N['rare_k10'] = f2(np.mean([r['rec']['rare'] for r in base])); N['rare_dense'] = f2(np.mean([r['rec']['rare'] for r in dense]))
N['fam_loss'] = f2(max(famrec(dense, f) - famrec(base, f) for f in fams))
N['f1_k10'] = f3(mean(base, 'f1')); N['f1_noef'] = f3(mean(noef, 'f1'))
N['res_ratio'] = f2(mean(base, 'res_ratio'))
N['res_ratio_noef'] = '0'
N['res_last'] = f2(mean(base, 'res_ratio_last'))
N['f1_dense'] = f3(mean(dense, 'f1')); N['e_dense'] = f1(mean(dense, 'energy')); N['e_k10'] = f1(mean(base, 'energy'))
worst = max(fams, key=lambda f: famrec(dense, f) - famrec(base, f))
gap = famrec(dense, worst) - famrec(base, worst)
N['fam_clause'] = (', and on every fault family recall is at least as high as with dense updates' if gap <= 0.005 else
                   f', and the largest per-family loss is {gap:.2f} ({worst})')
# paired tests for the text
from scipy.stats import wilcoxon
def paired(a, b, k='f1'):
    da = {r['seed']: r[k] for r in a}; db = {r['seed']: r[k] for r in b}
    s_ = sorted(set(da) & set(db)); x = np.array([da[q] - db[q] for q in s_])
    p = wilcoxon(x).pvalue if len(x) > 5 and np.any(x != 0) else 1.0
    return float(x.mean()), float(p), len(x)
pk = []
for name, kw in cfgs:
    rs = A(**kw)
    if rs and kw:
        pr = paired(rs, base); print('  paired vs base', name, pr)
        if 'ef' not in kw and kw.get('k_ratio') != 1.0:
            pk.append(pr)
N['p_dense'] = f'{paired(dense, base)[1]:.2f}'; N['p_noef'] = f'{paired(noef, base)[1]:.4f}'
pd_, pn_ = paired(dense, base), paired(noef, base)
if pn_[1] < 0.05:
    N['ef_sentence'] = f'Error feedback is what keeps training stable: without it F1 falls from {f3(mean(base, "f1"))} to {f3(mean(noef, "f1"))} ($p={pn_[1]:.3f}$).'
    N['ef_sentence_resp'] = f'error feedback matters: without it global F1 falls from {f3(mean(base, "f1"))} to {f3(mean(noef, "f1"))} (p = {pn_[1]:.3f}).'
else:
    N['ef_sentence'] = f'Without error feedback F1 is {f3(mean(noef, "f1"))} against {f3(mean(base, "f1"))} ($p={pn_[1]:.2f}$, not significant).'
    N['ef_sentence_resp'] = f'without error feedback global F1 is {f3(mean(noef, "f1"))} against {f3(mean(base, "f1"))} (p = {pn_[1]:.2f}, not significant).'
N['ef_sentence_short'] = (f'without error feedback it falls from {f3(mean(base, "f1"))} to {f3(mean(noef, "f1"))} ($p={pn_[1]:.3f}$).' if pn_[1] < 0.05 else f'without error feedback it is {f3(mean(noef, "f1"))} ($p={pn_[1]:.2f}$).')
if pd_[1] < 0.05 and pd_[0] > 0:
    N['dense_sentence'] = f'Dense updates reach a slightly higher global F1 ({f3(mean(dense, "f1"))}, $p={pd_[1]:.3f}$), at {f1(mean(dense, "energy"))} instead of {f1(mean(base, "energy"))}\\,J over 200 rounds.'
else:
    N['dense_sentence'] = f'Dense updates give global F1 {f3(mean(dense, "f1"))} ($p={pd_[1]:.2f}$ against top-10\\%) at {f1(mean(dense, "energy"))} instead of {f1(mean(base, "energy"))}\\,J over 200 rounds.'
N['max_kb'] = f'{max(abs(x[0]) for x in pk):.3f}'; N['p_min_kb'] = f'{min(x[1] for x in pk):.2f}'
up_share = 0.03
k5 = A(k_ratio=0.05); b4 = A(bits=4)
N['save'] = f'{100 * max(1 - mean(k5, "energy") / mean(base, "energy"), 1 - mean(b4, "energy") / mean(base, "energy")):.1f}'

# ---------------- B: end-to-end quantization ------------------------------------------------------
def B(q, sf):
    return grp('B', lambda k_, g: bool(k_.get('quant_path')) == q and (k_.get('attack') == 'signflip') == sf)
dc = paired(B(True, False), B(False, False)); ds = paired(B(True, True), B(False, True))
print('B clean', dc, 'sf', ds)
sg = lambda x: ('$+$' if x >= 0 else '$-$') + f'{abs(x):.3f}'
N['dq_clean'] = sg(dc[0]); N['dq_sf'] = sg(ds[0])

# ---------------- C: quarantine ---------------------------------------------------------------------
def Cq(cond):
    return grp('C', cond)
def fq(rs, mal=0.0):
    hon = 100 * (1 - mal)
    return 100 * np.mean([r['q_honest'] / (hon * 200) for r in rs])
def tq(rs, mal=0.2):
    return 100 * np.mean([r['q_mal'] / (100 * mal * 200) for r in rs])
for a, tagx in ((0.1, '01'), (0.5, '05'), (10.0, '10')):
    for mc, t in ((False, 'd'), (True, 'm')):
        rs = Cq(lambda k_, g, a=a, mc=mc: g.get('alpha') == a and k_.get('mcos') == mc and not k_.get('mal_frac'))
        N[f'fq_{t}_{tagx}'] = f2(fq(rs)); print('C', a, mc, len(rs), N[f'fq_{t}_{tagx}'], 'F1', f3(mean(rs, 'f1')))
for mc, t in ((False, 'd'), (True, 'm')):
    rs = Cq(lambda k_, g, mc=mc: k_.get('attack') == 'signflip' and k_.get('mcos') == mc)
    N[f'fq_{t}_sf'] = f2(fq(rs, 0.2)); N[f'tq_{t}_sf'] = f1(tq(rs)); print('C sf', mc, len(rs), N[f'fq_{t}_sf'], N[f'tq_{t}_sf'])
for st, t in ((False, 'ct'), (True, 'ct_st')):
    rs = Cq(lambda k_, g, st=st: k_.get('attack') == 'coordtarget' and bool(k_.get('sup_test')) == st)
    N[f'fq_{t}'] = f2(fq(rs, 0.2)); N[f'tq_{t}'] = f1(tq(rs)); print('C ct', st, len(rs), N[f'fq_{t}'], N[f'tq_{t}'], 'F1', f3(mean(rs, 'f1')))

# ---------------- D: ablation -----------------------------------------------------------------------
def D(v, sf):
    def c(k_, g):
        if (k_.get('attack') == 'signflip') != sf:
            return False
        flags = dict(psel=k_.get('psel', True), compress=k_.get('compress', True), ea_ch=k_.get('ea_ch', None),
                     robust=k_.get('robust', True), mcos=k_.get('mcos'))
        want = dict(psel=True, compress=True, ea_ch=None, robust=True, mcos=True); want.update(v)
        return flags == want
    return grp('D', c)
VAR = [('\\textbf{EASFL-M (full)}', {}, 558), ('w/o participant selection', dict(psel=False), 317),
       ('w/o compression', dict(compress=False), 223), ('w/o energy-aware CH (LEACH)', dict(ea_ch=False), 160),
       ('w/o robust filter and quarantine', dict(robust=False), 558), ('dense instead of mask-aware filter', dict(mcos=False), 558)]
rows = []
for name, v, fnd in VAR:
    c_, s_ = D(v, False), D(v, True)
    print('D', name, len(c_), len(s_), f3(mean(c_, 'f1')), f3(mean(s_, 'f1')), f3(mean(c_, 'f1net')), f1(mean(c_, 'energy')))
    rows.append(f'{name} & {f3(mean(c_, "f1"))} & {f3(mean(s_, "f1"))} & {f3(mean(c_, "f1net"))} & {f1(mean(c_, "energy"))} & {fnd}\\\\')
full_c, full_s = D({}, False), D({}, True)
alive_all = all(r['alive'] == 100 for r in full_c)
rows.append(f'w/o personalization & {f3(mean(full_c, "f1"))} & {f3(mean(full_s, "f1"))} & {f3(mean(full_c, "f1")) if alive_all else "--"} & {f1(mean(full_c, "energy"))} & 558\\\\')
N['abl_rows'] = '\n'.join(rows)
N['abl_e_full'] = f1(mean(full_c, 'energy')); N['abl_e_nocomp'] = f1(mean(D(dict(compress=False), False), 'energy'))
N['abl_e_nopsel'] = f1(mean(D(dict(psel=False), False), 'energy'))
N['abl_sf_full'] = f2(mean(full_s, 'f1')); N['abl_sf_norob'] = f2(mean(D(dict(robust=False), True), 'f1'))
N['abl_sf_dense'] = f2(mean(D(dict(mcos=False), True), 'f1'))
N['abl_net_full'] = f2(mean(full_c, 'f1net')); N['abl_net_nopers'] = f2(mean(full_c, 'f1'))
nc_c, nc_s = D(dict(compress=False), False), D(dict(compress=False), True)
N['abl_c_full'] = f3(mean(full_c, 'f1')); N['abl_c_nocomp'] = f3(mean(nc_c, 'f1'))
N['abl_sf_nocomp'] = f2(mean(nc_s, 'f1')); N['abl_net_nocomp'] = f2(mean(nc_c, 'f1net'))

# paired ablation statistics against the full model
def pdiff(v, sf, key):
    a = {r['seed']: r[key] for r in D(v, sf)}; b = {r['seed']: r[key] for r in D({}, sf)}
    q = sorted(set(a) & set(b)); d = np.array([a[x] - b[x] for x in q])
    return float(d.mean()), (float(wilcoxon(d).pvalue) if np.any(d != 0) else 1.0)
def fp(pv):
    return '$p<0.001$' if pv < 0.001 else f'$p={pv:.3f}$'
pc = [pdiff(v, False, 'f1')[1] for v in (dict(psel=False), dict(compress=False), dict(ea_ch=False), dict(mcos=False))]
N['abl_pclean'] = f'{min(pc):.2f}'
d, pv = pdiff(dict(compress=False), False, 'f1net'); N['abl_nc_net'] = f'{d:+.3f}'.replace('-', '$-$'); N['abl_nc_net_p'] = fp(pv)
d, pv = pdiff(dict(ea_ch=False), True, 'f1net'); N['abl_ea_sf'] = f'{d:+.3f}'.replace('+', '$+$').replace('-', '$-$'); N['abl_ea_sf_p'] = fp(pv)
d, pv = pdiff(dict(mcos=False), False, 'f1net'); N['abl_de_c'] = f'{d:+.3f}'.replace('-', '$-$'); N['abl_de_c_p'] = fp(pv)
d, pv = pdiff(dict(mcos=False), True, 'f1net'); N['abl_de_s'] = f'{d:+.3f}'.replace('-', '$-$'); N['abl_de_s_p'] = fp(pv)
json.dump(N, open('../paper_iotj_revision/r1_numbers.json', 'w'), indent=1)
for k_, v in N.items():
    if '\n' not in str(v):
        print(k_, '=', v)
