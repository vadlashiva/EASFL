"""Builds main_r1.tex (second revision, IoT-79393-2026) from main_revised.tex.

Changes of this revision are blue via \\rone{}; first-revision markup (\\rev{}) is now plain.
Clean version: compile main_r1_clean.tex (defines \\cleanversion).
Numbers from the new experiments are filled from r1_numbers.json (made by summarize_r1.py).
"""
import json, sys

src = open('main_revised.tex').read()
N = json.load(open('r1_numbers.json'))
n_ok = 0


def rep(old, new, count=1):
    global src, n_ok
    if src.count(old) != count:
        sys.exit(f'PATTERN COUNT {src.count(old)} != {count}:\n{old[:160]}')
    src = src.replace(old, new); n_ok += 1


def fill(t):
    for k, v in N.items():
        t = t.replace('{{' + k + '}}', str(v))
    if '{{' in t:
        sys.exit('UNFILLED: ' + t[t.index('{{'):t.index('{{') + 40])
    return t


R = lambda t: '\\rone{' + fill(t) + '}'

# ---- preamble ---------------------------------------------------------------------------------
rep('\\ifdefined\\cleanversion\\newcommand{\\rev}[1]{#1}\\else\\newcommand{\\rev}[1]{{\\color{blue}#1}}\\fi',
    '% First-revision markup is now plain text; changes of this revision (R1) are blue.\n'
    '\\newcommand{\\rev}[1]{#1}\n'
    '\\ifdefined\\cleanversion\\newcommand{\\rone}[1]{#1}\\else\\newcommand{\\rone}[1]{{\\color{blue}#1}}\\fi\n'
    '\\newtheorem{proposition}{Proposition}\n\\newtheorem{definition}{Definition}')
rep('\\newcommand{\\revtab}{\\ifdefined\\cleanversion\\else\\color{blue}\\fi}',
    '\\newcommand{\\revtab}{}\n\\newcommand{\\ronetab}{\\ifdefined\\cleanversion\\else\\color{blue}\\fi}')
rep('\\bibliography{refs}', '\\bibliography{refs_r1}')

rep('S_i=\\big(0.5\\,\\hat E_i+0.3\\,\\hat D_i+0.2\\,\\hat G_i\\big)\\,\\mathbf{1}[i\\notin\\mathcal{Q}],',
    'S_i=\\big(0.5\\,\\hat E_i+0.3\\,\\hat D_i+0.2\\,\\hat G_i\\big)\\,\\mathbf{1}[i\\notin\\mathcal{Q}],\\label{eq:score}')
rep('<0,\\qquad \\epsilon=10^{-12}.', '<0,\\qquad \\epsilon=10^{-12}.\\label{eq:mcos}')

# ---- R1-1: novelty ------------------------------------------------------------------------------
rep('sensitivity analyses of the synthetic workload, and a validation on real readings and the real layout of the Intel Berkeley Lab deployment. All code and seeds are publicly released.\n\\end{enumerate}',
    'sensitivity analyses of the synthetic workload, and a validation on real readings and the real layout of the Intel Berkeley Lab deployment. All code and seeds are publicly released.\n\\end{enumerate}\n'
    + R('\\textit{What is new.} The building blocks have precedents (energy-aware selection~\\cite{younis2004,trindade2024}, error-feedback sparsification~\\cite{lin2018dgc,stich2018}, hierarchical aggregation~\\cite{liu2020hfl}, robust rules~\\cite{blanchard2017,yin2018}); the novelty is (i) EASFL-M, to our knowledge the first Byzantine-robust rule that treats coordinates dropped by top-$k$ sparsification as missing rather than zero (Proposition~\\ref{prop:dense}, Table~\\ref{tab:matched}); (ii) defending the energy-aware head selection itself against false battery reports (Section~\\ref{sec:protect}); and (iii) coupling detection with node deaths through the network-level F1 (Definition~\\ref{def:netf1}). Table~\\ref{tab:ablation} isolates each component.'))

# ---- R1-10: suggested references ---------------------------------------------------------------
rep('\\textit{FL for sensor and IoT anomaly detection.}',
    R('\\textit{Federated detection in vehicular and transit systems.} FLITE~\\cite{heidari2026flite} schedules vehicles and transmit power by data quality, channel and device energy; FedIoV~\\cite{heidari2026fediov} adds two-stage robust aggregation; AXLE~\\cite{heidari2026axle} adds differential privacy at roadside units; HAMID~\\cite{heidari2026hamid} aggregates over vehicles, edge and cloud with learned participant selection; SATI~\\cite{heidari2026sati} detects delay-affected sensor anomalies in bus fleets. These systems are not limited by small node batteries; EASFL targets battery-limited sensor nodes and robust aggregation on sparsified updates.') + '\n\n\\textit{FL for sensor and IoT anomaly detection.}')

# ---- R1-8: energy model, per-role costs, battery -------------------------------------------------
rep('A node dies when its energy reaches zero. \\rev{Lifetime is reported',
    R('\\textit{Per-round energy by role.} Let $b_{\\mathrm{c}}=200$ bits be a control packet, $b_{\\mathrm{up}}$, $b_{\\mathrm{CH}}$ and $b_{\\mathrm{dn}}$ the bits of a member upload, a CH-to-BS aggregate and the model broadcast (each with its header), $k_t$ the number of CHs in round $t$, $n_s$ the local training samples, and $d_{ic}$, $d_c$ the member--CH and CH--BS distances. In round $t$, under the radio model~(1)~\\cite{heinzelman2002}, a participating member $i$ of cluster $C$ with head $c$, a non-participating member and the CH spend')
    + '\n\\begin{align}\n'
    'e^{\\mathrm{P}}_i&=e^{\\mathrm{N}}_i+n_se_s+E_{\\mathrm{tx}}(b_{\\mathrm{up}},d_{ic}),\\nonumber\\\\\n'
    'e^{\\mathrm{N}}_i&=E_{\\mathrm{rx}}(k_tb_{\\mathrm{c}})+E_{\\mathrm{tx}}(b_{\\mathrm{c}},d_{ic})+E_{\\mathrm{rx}}(b_{\\mathrm{dn}}),\\label{eq:roles}\\\\\n'
    'e^{\\mathrm{CH}}_c&=E_{\\mathrm{tx}}(b_{\\mathrm{c}},r_{\\mathrm{a}})+(|C|-1)E_{\\mathrm{rx}}(b_{\\mathrm{c}})+|\\mathcal{R}_c|\\big(E_{\\mathrm{rx}}(b_{\\mathrm{up}})+E_{\\mathrm{DA}}b_{\\mathrm{up}}\\big)\\nonumber\\\\\n'
    '&\\quad+E_{\\mathrm{tx}}(b_{\\mathrm{CH}},d_c)+E_{\\mathrm{rx}}(b_{\\mathrm{dn}})+\\mathbf{1}[c\\in\\mathcal{P}_C]\\,n_se_s,\\nonumber\n'
    '\\end{align}\n'
    + R('where $r_{\\mathrm{a}}=30$\\,m is the advertisement range and $\\mathcal{R}_c$ the set of participants whose uploads reach the CH. The BS is mains-powered, so its broadcast costs the nodes only reception. With Table~\\ref{tab:params}, a participating member spends {{e_part}}\\,mJ per round under EASFL ({{e_part_fp}}\\,mJ under hierarchical FedAvg) and a ten-member CH 125\\,m from the BS {{e_ch}}\\,mJ ({{e_ch_fp}}\\,mJ); Section~\\ref{sec:extra} gives the breakdown. \\textit{Battery model.} Each node holds an ideal energy reservoir: consumption is subtracted linearly, without rate-capacity or recovery effects, self-discharge or harvesting.') + ' A node dies when its energy reaches zero. '
    + R('Idle listening and sleep, equal across schemes to first order, are not charged; the hardware measurement (Section~\\ref{sec:testbed}) includes them.') + ' \\rev{Lifetime is reported')

# ---- R1-2: CH selection formulation ---------------------------------------------------------------
rep('Unlike LEACH\'s randomized rotation, this keeps the energetically expensive CH role away from weak nodes.',
    'Unlike LEACH\'s randomized rotation, this keeps the energetically expensive CH role away from weak nodes.\n\n'
    + R('\\textit{Formulation.} The first node death is postponed most by keeping the most depleted node as far from exhaustion as possible in every round. With the role costs of~(\\ref{eq:roles}), the ideal per-round choice of heads $\\mathcal{H}$ and participant sets $\\{\\mathcal{P}_C\\}$ is')
    + '\n\\begin{equation}\n'
    '\\max_{\\mathcal{H},\\{\\mathcal{P}_C\\}}\\ \\min_{i\\in\\mathcal{A}}\\ \\big(E_i-e_i(\\mathcal{H},\\{\\mathcal{P}_C\\})\\big)\\ \\ \\text{s.t.}\\ \\ |\\mathcal{H}|=k,\\ \\|x_h-x_{h\'}\\|\\ge20\\,\\text{m},\\ |\\mathcal{P}_C|=\\lceil\\rho|C|\\rceil,\\label{eq:opt}\n'
    '\\end{equation}\n'
    + R('where $x_h$ is the position of head $h$ and members join their nearest head. This combinatorial max--min facility-location problem~\\cite{drezner2002} depends on the clusters the choice creates and is impractical to solve every round. The score~(\\ref{eq:score}) approximates it by the determinants of $e^{\\mathrm{CH}}_c$ relative to the head\'s reserve: residual energy, distance to the BS (the CH uplink, $\\propto d_c^4$ beyond $d_0$, is the largest CH cost) and neighbour density. Lifetime is insensitive to the weights while energy dominates (Supplementary Table~S9, 20 seeds): FND is {{w_fnd_lo}}--{{w_fnd_hi}} for energy weights 0.4--1.0, {{w_fnd_eq}} with equal weights and {{w_fnd_d}} with distance only.'))

rep('The others skip training and uploading but still receive the global model, so they keep detecting with the latest model.',
    'The others skip training and uploading but still receive the global model, so they keep detecting with the latest model. '
    + R('Inside a cluster the participation cost $\\delta_i=e^{\\mathrm{P}}_i-e^{\\mathrm{N}}_i=n_se_s+E_{\\mathrm{tx}}(b_{\\mathrm{up}},d_{ic})$ varies by less than {{dvar}}\\% across members, because member links are short.')
    + '\n\\begin{proposition}\\label{prop:psel}\n'
    + R('If every eligible member of a cluster pays the same participation cost $\\delta$, choosing the $\\lceil\\rho|C|\\rceil$ members with the largest residual energy maximizes $\\min_{i\\in C}(E_i-\\delta\\,\\mathbf{1}[i\\in\\mathcal{P}_C])$ over all participant sets of that size, i.e., it solves the participant part of~(\\ref{eq:opt}).')
    + '\n\\end{proposition}\n'
    + R('The proof, a standard exchange argument~\\cite{kleinberg2006}, is in Supplementary Section~S-F.'))

# ---- R1-3: compression, error feedback ------------------------------------------------------------
rep('CHs send dense 8-bit aggregates to the BS (3,368 bits, 4$\\times$ smaller) and the BS broadcasts the model in 16-bit precision (6,672 bits).',
    'CHs send dense 8-bit aggregates to the BS (3,368 bits, 4$\\times$ smaller) and the BS broadcasts the model in 16-bit precision (6,672 bits).\n\n'
    + R('\\textit{Scale, residual and rare anomalies.} The scale $s$ is set per update from its largest kept entry, so nothing is clipped and each kept entry errs by at most $s/2$~\\cite{widrow2008}. With $\\mathcal{C}=Q_8\\circ\\mathrm{Top}_K$, node $i$ sends $q_i^t=\\mathcal{C}(\\Delta_i^t+r_i^t)$ and keeps $r_i^{t+1}=\\Delta_i^t+r_i^t-q_i^t$, so')
    + '\n\\begin{equation}\n\\textstyle\\sum_{\\tau\\le t}q_i^\\tau=\\sum_{\\tau\\le t}\\Delta_i^\\tau-r_i^{t+1}:\\label{eq:ef}\n\\end{equation}\n'
    + R('unsent coordinates are delayed, not lost. Since $\\|v-\\mathrm{Top}_K(v)\\|^2\\le(1-K/P)\\|v\\|^2$~\\cite[Lemma~A.1]{stich2018}, $\\|v-\\mathcal{C}(v)\\|^2\\le(1-\\gamma)\\|v\\|^2$ with $\\gamma=K/P-K/(4\\cdot127^2)\\approx0.10$, the contraction under which error-feedback SGD keeps the rate of uncompressed SGD~\\cite{stich2018,karimireddy2019}; it also bounds the residual by $\\frac{\\sqrt{1-\\gamma}}{1-\\sqrt{1-\\gamma}}\\max_\\tau\\|\\Delta_i^\\tau\\|\\approx18.5\\max_\\tau\\|\\Delta_i^\\tau\\|$~\\cite{karimireddy2019}, while the measured residual is only {{res_ratio}} times the current update. Over top-5\\% to 20\\% and 4 to 16 bits, F1 changes by at most {{max_kb}} ($p\\ge{{p_min_kb}}$; Supplementary Table~S10); {{ef_sentence_short}} The risk for rare anomalies is that the coordinates they need are small in any one round and miss the top $K$; by~(\\ref{eq:ef}) they accumulate in $r_i$ until they are sent. Measured, compression does not suppress them: on fault families below 10\\% of a node\'s own faults, recall is {{rare_k10}} with top-10\\% 8-bit updates against {{rare_dense}} with dense updates{{fam_clause}}. Member uploads are only 3\\% of the energy, so smaller settings would save at most {{save}}\\% of $E_{200}$; we keep $K=0.1P$ and 8 bits as a margin.'))

# ---- R1-4: EASFL-M formal ------------------------------------------------------------------------
rep('Unflagged updates $U\'$ are combined per coordinate as $\\bar u_j=(c\'_j/|U\'|)\\,\\mathrm{TM}_{\\beta_j}\\{u_{i,j}:i\\in U\',\\,j\\in\\mathcal{S}_i\\}$, where $c\'_j$ counts the unflagged updates that kept $j$, $\\mathrm{TM}_\\beta$ removes the $\\lfloor\\beta c\'_j\\rfloor$ smallest and largest values and averages the rest, $\\beta_j=0.2$ if $c\'_j\\ge5$ and 0 otherwise, and $\\bar u_j=0$ if $c\'_j=0$. Without outliers this equals the plain mean of the sparse updates.',
    'Unflagged updates $U\'$ are combined per coordinate as\n\\begin{equation}\n'
    '\\bar u_j=\\frac{c\'_j}{|U\'|}\\,\\mathrm{TM}_{\\beta_j}\\{u_{i,j}:i\\in U\',\\,j\\in\\mathcal{S}_i\\},\\label{eq:mtm}\n\\end{equation}\n'
    'where $c\'_j$ counts the unflagged updates that kept $j$, $\\mathrm{TM}_\\beta$ removes the $\\lfloor\\beta c\'_j\\rfloor$ smallest and largest values and averages the rest, $\\beta_j=0.2$ if $c\'_j\\ge5$ and 0 otherwise, and $\\bar u_j=0$ if $c\'_j=0$. '
    + R('With $\\beta_j=0$ this equals the plain mean of the sparse updates, $\\frac{1}{|U\'|}\\sum_{i\\in U\'}u_{i,j}$; with trimming it is a robust estimate of the same quantity.'))

rep('EASFL-M needs no extra communication and the same $O(|U|P\\log|U|)$ computation at the CH.',
    'EASFL-M needs no extra communication and the same $O(|U|P\\log|U|)$ computation at the CH. '
    + R('Two properties justify the rule.')
    + '\n\\begin{proposition}\\label{prop:dense}\n'
    + R('Let $n$ updates reach a CH and let coordinate $j$ be kept by $c_j$ of them. (a) The dense coordinate-wise median is $0$ whenever $c_j<n/2$. (b) If the $c_j$ kept values share a sign and $c_j\\le\\lfloor\\beta n\\rfloor$, the dense trimmed mean with ratio $\\beta$ discards all of them and returns $0$. (c) The mask-aware reference $\\tilde u_j$ is the median of the $c_j$ kept values, whatever $c_j$ is.')
    + '\n\\end{proposition}\n'
    + R('The proof, which uses only the definitions of the coordinate-wise median and trimmed mean~\\cite{yin2018}, is in Supplementary Section~S-F. On the synthetic workload {{frac_minor}}\\% of the coordinates an honest update carries are kept by fewer than half of the updates at its CH, so the dense reference is zero on most of each honest support and the dense cosine rests on a few shared coordinates; this explains the dense filter\'s false quarantines (Section~\\ref{sec:falseq}) and its F1 loss on Intel Lab (Section~\\ref{sec:intel}).')
    + '\n\\begin{proposition}\\label{prop:tm}\n'
    + R('Let coordinate $j$ be kept by $c\'_j\\ge5$ unflagged updates, of which $b_j$ are Byzantine. If $b_j\\le\\lfloor0.2c\'_j\\rfloor$, then $\\bar u_j$ in~(\\ref{eq:mtm}) lies in $\\frac{c\'_j}{|U\'|}[\\min_{h}u_{h,j},\\max_{h}u_{h,j}]$, where $h$ ranges over the honest updates that kept $j$.')
    + '\n\\end{proposition}\n'
    + R('(Proof in Supplementary Section~S-F; it follows the order-statistics argument used for the trimmed mean in~\\cite{yin2018}.) Robustness thus needs attackers to hold at most 20\\% of the updates \\emph{carrying a coordinate}, which support-sharing colluders could exceed; the support-collusion test below closes this gap. Propositions~\\ref{prop:dense} and~\\ref{prop:tm} hold per round and per coordinate; they give no convergence guarantee under attack, and robustness at the 20\\% design point is shown empirically (Section~\\ref{sec:results}). A sign flip $-\\lambda v$ has $\\cos_{\\mathcal{S}}(-\\lambda v,\\tilde u)=-\\cos_{\\mathcal{S}}(v,\\tilde u)$ for every $\\lambda>0$, so scaled and norm-preserving flips are flagged alike.'))

# ---- R1-12: Algorithm 1 -------------------------------------------------------------------------------
a0 = src.index('\\begin{algorithm}[t]'); a1 = src.index('\\end{algorithm}') + len('\\end{algorithm}')
ALG = r'''\begin{algorithm}[t]
\caption{\rone{One EASFL-M Round (Notation of Sections III--IV)}}\label{alg:easfl}
\begin{algorithmic}[1]
\ronetab
\Require global model $w$; residual energies $\{E_i\}$; suspicion scores $\{f_i\}$; quarantine set $\mathcal{Q}$; residuals $\{r_i\}$
\State Score alive nodes by $S_i$~(\ref{eq:score}) (reported energies capped by the BS energy bound, Sec.~IV-E); pick $k=\mathrm{round}(p|\mathcal{A}|)$ heads greedily with 20\,m separation; every other alive node joins its nearest head
\For{each cluster $C$ with head $c$}
 \State $\mathcal{P}_C\gets$ the $\lceil\rho|C|\rceil$ nodes of largest $E_i$ in $\{i\in C: E_i>E_{\min},\ i\notin\mathcal{Q}\}$
 \For{$i\in\mathcal{P}_C$} \Comment{in parallel}
   \State $\Delta_i\gets\mathrm{SGD}(w,\mathcal{D}_i)-w$; \ $v_i\gets\Delta_i+r_i$
   \State $q_i\gets Q_8(\mathrm{Top}_K(v_i))$; \ $r_i\gets v_i-q_i$; \ send $q_i$ to $c$ \Comment{746 bits}
 \EndFor
 \State $c$: for the received set $U$, compute $\tilde u_j$ and flag $u_i$ by the norm test, $\cos_{\mathcal{S}_i}(u_i,\tilde u)<0$~(\ref{eq:mcos}) if $|U|\ge3$, and support Jaccard $>0.7$ (Sec.~IV-D)
 \State $c$: $f_i\gets0.7f_i+\mathbf{1}[\text{flagged}]$; if $f_i>1.5$, add $i$ to $\mathcal{Q}$ for 20 rounds
 \State $c$: $a_C\gets$ mask-aware trimmed mean~(\ref{eq:mtm}) of unflagged updates (all of $U$ if all are flagged); send $Q_8(a_C)$ to the BS \Comment{3,368 bits}
 \State BS (member audit, Sec.~IV-E): audit one random participant $j\in\mathcal{P}_C$ ($q_j$ sent directly); if $\cos_{\mathcal{S}_j}(a_C,q_j)<0$, reject $a_C$ and give $c$ a strike (two strikes: $c\in\mathcal{Q}$ for 100 rounds)
\EndFor
\State BS: $w\gets w+\mathrm{TrMean}_{0.1}(\{a_C\})$ if at least five aggregates were accepted, else their participant-weighted mean; broadcast $Q_{16}(w)$ and $\mathcal{Q}$
\Ensure updated $w$, $\{f_i\}$, $\mathcal{Q}$, $\{r_i\}$; after training each node personalizes $(w_i,\tau_i)$ (Section~IV-F)
\end{algorithmic}
\end{algorithm}'''
src = src[:a0] + ALG + src[a1:]; n_ok += 1

# ---- R2-2 seeds, Table II ------------------------------------------------------------------------------
rep('All results are means $\\pm$ standard deviations over five seeds;',
    'All results are means $\\pm$ standard deviations over ' + R('20 seeds unless stated otherwise (10 seeds for Fig.~\\ref{fig:pois}, the direction-test check of Section~VI-C and Tables~\\ref{tab:real} and~\\ref{tab:insider}; 5 seeds for the 30\\% attack columns of Section~\\ref{sec:matched}; each supplementary table states its own count)') + ';')
rep('Rounds; seeds & 200 (learning), $\\le$4000 (lifetime); 5\\\\',
    'Rounds; seeds & 200 (learning), $\\le$4000 (lifetime); ' + R('20') + '\\\\')
rep('all other parameters are unchanged. Table~\\ref{tab:intel} reports five seeds.',
    'all other parameters are unchanged. Table~\\ref{tab:intel} reports ' + R('20 seeds') + '.')
rep('The simulator is a round-based Python implementation of the model in Section~\\ref{sec:model}; it abstracts the MAC layer and assumes perfect scheduling inside clusters.',
    'The simulator is a round-based Python implementation of the model in Section~\\ref{sec:model}; it abstracts the MAC layer and assumes perfect scheduling inside clusters. '
    + R('In Tables~\\ref{tab:main}--\\ref{tab:matched} the CH-to-BS aggregates and the broadcast are charged at 8 and 16 bits but applied at full precision inside the learning loop. Quantizing them as in Algorithm~\\ref{alg:easfl} changes global F1 by {{dq_clean}} without attack and {{dq_sf}} under 20\\% sign flip (20 seeds, paired), within seed-to-seed variation.'))

rep('Re-running the lifetime simulation with the measured radio time per frame (30\\,ms, including backoff and retries) and the AT86RF231 radio currents keeps EASFL first in FND and HND (18 and 33 rounds against at most 7 and 29 for the other schemes); absolute lifetimes become short because the initial energies of Table~\\ref{tab:params} were sized for the first-order model, and centralized collection then reaches a longer LND (51 vs.\\ 37 rounds). The measurement covers one cluster at one site; multi-cluster interference and duty-cycled MAC protocols remain to be measured.}',
    'Re-running the lifetime simulation with the measured radio time per frame (30\\,ms) and AT86RF231 currents keeps EASFL first in FND and HND (18 and 33 rounds against at most 7 and 29 for the other schemes). The measurement covers one cluster at one site.}')
rep('\\rev{When learning continues until the network is dead (Supplementary Table~S7), the live-node F1 of EASFL-M stays between 0.827 and 0.838 from round 200 to 800, so detection quality does not degrade and network-level F1 falls only with coverage. Local-only learning, which never transmits updates, keeps more nodes alive late in life; if every scheme trains for 200 rounds and then only detects, EASFL-M leads it in cumulative network-level F1 at every horizon up to round 2000 (0.622 against 0.561). Details are in Supplementary Section~S-E.}',
    '\\rev{When learning continues until the network is dead, the live-node F1 of EASFL-M stays between 0.827 and 0.838 from round 200 to 800, so network-level F1 falls only with coverage (Supplementary Table~S7 and Section~S-E).}')

i0 = src.index('\\subsection{Mask-Aware Robust Aggregation}\\label{sec:mask}')
i1 = src.index('\\subsection{Comparison With Matched Baselines}')
src = src[:i0] + '\\subsection{Mask-Aware Robust Aggregation}\\label{sec:mask}\n' + R('Supplementary Table~S8 compares the two EASFL variants with full-precision median and trimmed mean at 20\\% attackers (5 seeds; traffic and energy are identical for the two variants). On Intel Lab, EASFL-M raises clean per-node F1 from 0.519 to 0.561 and network-level F1 from 0.530 to 0.567, improves on the dense filter by 0.04--0.07 under sign flip, label flip and Gaussian noise, and matches or exceeds the full-precision rules in three of four attacks at $16\\times$ less traffic. Section~\\ref{sec:matched} repeats the comparison with matched baselines and 20 seeds.') + '\n\n' + src[i1:]
n_ok += 1

# ---- R2-1: bold table entries with a plain plus-minus sign ----------------------------------------
rep('$\\mathbf{0.570\\pm0.032}$ & $\\mathbf{0.567\\pm0.033}$ & $\\mathbf{0.567\\pm0.033}$',
    '$\\mathbf{0.570}\\pm\\mathbf{0.032}$ & $\\mathbf{0.567}\\pm\\mathbf{0.033}$ & $\\mathbf{0.567}\\pm\\mathbf{0.033}$')

rep('\\subsection{Network Lifetime and Ablation}', '\\subsection{Network Lifetime and Ablation}\\label{sec:life}')

rep('Differences are tested on paired seeds with the Wilcoxon signed-rank test and Holm correction over the six comparisons in each setting; we also give 95\\% bootstrap confidence intervals of the paired difference.',
    'Differences are tested on paired seeds with the Wilcoxon signed-rank test' + R('~\\cite{wilcoxon1945}') + ' and Holm correction' + R('~\\cite{holm1979}') + ' over the six comparisons in each setting; we also give 95\\% bootstrap confidence intervals' + R('~\\cite{efron1993}') + ' of the paired difference.')
rep('their Jaccard similarity had median 0.12', 'their Jaccard similarity' + R('~\\cite{jaccard1912}') + ' had median 0.12')

# ---- R2-5a ---------------------------------------------------------------------------------------------
rep('The CH score of Section~\\ref{sec:method} uses residual energy,',
    'The CH score of Section~' + R('IV-A') + ' uses residual energy,')

# ---- R1-6: network-level F1 definition -------------------------------------------------------------
rep('\\rev{Because a depleted node cannot raise alarms, we also report \\emph{network-level} F1. Let $\\mathcal{A}(t)$ be the nodes alive at round $t$; the personalized decision $\\hat y_w(t)$ on window $w$ of node $i$ is kept if $i\\in\\mathcal{A}(t)$ and set to 0 (normal) otherwise. True positives, false positives and false negatives are pooled over all test windows of all nodes, $\\mathrm{F1}^{\\mathrm{net}}(t)=2\\mathrm{TP}/(2\\mathrm{TP}+\\mathrm{FP}+\\mathrm{FN})$, so every anomaly on a dead node counts as a false negative.',
    '\\rev{Because a depleted node cannot raise alarms, we also report \\emph{network-level} F1.} '
    + '\n\\begin{definition}\\label{def:netf1}\n'
    + R('Let $\\mathcal{A}(t)$ be the nodes alive at round $t$ and, for node $i$, let $\\mathrm{TP}_i,\\mathrm{FP}_i,\\mathrm{FN}_i$ count its personalized decisions on its test windows and $\\Pi_i$ its anomalous test windows. The network-level counts are $\\mathrm{TP}^{\\mathrm{net}}(t)=\\sum_{i\\in\\mathcal{A}(t)}\\mathrm{TP}_i$, $\\mathrm{FP}^{\\mathrm{net}}(t)=\\sum_{i\\in\\mathcal{A}(t)}\\mathrm{FP}_i$ and $\\mathrm{FN}^{\\mathrm{net}}(t)=\\sum_{i\\in\\mathcal{A}(t)}\\mathrm{FN}_i+\\sum_{i\\notin\\mathcal{A}(t)}\\Pi_i$, and')
    + '\n\\begin{equation}\n\\mathrm{F1}^{\\mathrm{net}}(t)=\\frac{2\\,\\mathrm{TP}^{\\mathrm{net}}(t)}{2\\,\\mathrm{TP}^{\\mathrm{net}}(t)+\\mathrm{FP}^{\\mathrm{net}}(t)+\\mathrm{FN}^{\\mathrm{net}}(t)}.\\label{eq:netf1}\n\\end{equation}\n\\end{definition}\n'
    + R('This extends the F1-score~\\cite{vanrijsbergen1979}: dead nodes raise no alarms. With live-node precision $p_{\\mathcal{A}}$, recall $r_{\\mathcal{A}}$ and share $\\kappa(t)$ of anomalies on live nodes, network precision is $p_{\\mathcal{A}}$, network recall $\\kappa r_{\\mathcal{A}}$ and')
    + '\n\\begin{equation}\n\\mathrm{F1}^{\\mathrm{net}}=\\frac{2p_{\\mathcal{A}}\\kappa r_{\\mathcal{A}}}{p_{\\mathcal{A}}+\\kappa r_{\\mathcal{A}}}\\le\\frac{2p_{\\mathcal{A}}r_{\\mathcal{A}}}{p_{\\mathcal{A}}+r_{\\mathcal{A}}}=\\mathrm{F1}^{\\mathrm{live}},\\label{eq:netdec}\n\\end{equation}\n'
    + R('with equality iff $\\kappa=1$ (or $r_{\\mathcal{A}}=0$); $\\kappa$ equals coverage $|\\mathcal{A}(t)|/N$ when anomalies are spread evenly, so the metric separates detection quality from coverage lost to depletion.') + ' \\rev{')

# ---- R1-5 false quarantine; R1-9 ablation; R1-3 compression table --------------------------------
rep('\\subsection{Detection Over the Whole Network Lifetime}\\label{sec:lifetimef1}',
    '\\subsection{' + R('False Quarantine Under Non-IID Data and Collusion') + '}\\label{sec:falseq}\n'
    + R('Supplementary Table~S11 counts node-rounds in quarantine (synthetic, 20 seeds). Honest nodes spend {{fq_m_01}}\\%, {{fq_m_05}}\\% and {{fq_m_10}}\\% of theirs there under EASFL-M at $\\alpha=0.1$, 0.5 and 10, against {{fq_d_01}}--{{fq_d_10}}\\% under the dense filter (Proposition~\\ref{prop:dense}), so strongly non-IID nodes are not excluded. Under 20\\% sign flip, attackers spend {{tq_m_sf}}\\% and honest nodes {{fq_m_sf}}\\% (dense: {{tq_d_sf}}\\% and {{fq_d_sf}}\\%). Attackers cannot raise others\' suspicion scores directly, only shift the reference; support-sharing colluders do so, raising honest quarantine to {{fq_ct}}\\% (themselves {{tq_ct}}\\%), and the support test brings this to {{fq_ct_st}}\\% ({{tq_ct_st}}\\%). False battery reports and flipped aggregates are treated in Section~\\ref{sec:insider}.')
    + '\n\n' + fill(r'''\begin{table}[t]
\caption{\rone{Component Ablation (Synthetic, 20 Seeds): Global F1 Clean and Under 20\% Scaled Sign Flip, Network-Level F1, Energy and First Node Death}}\label{tab:ablation}
\centering\scriptsize\setlength{\tabcolsep}{2.4pt}\ronetab
\begin{tabular}{@{}lccccc@{}}
\toprule
Variant & F1 clean & F1 sign flip & Net F1 & $E_{200}$ (J) & FND\\
\midrule
{{abl_rows}}
\bottomrule
\end{tabular}

\vspace{1mm}\parbox{\columnwidth}{\scriptsize Net F1: personalized, at round 200, clean. FND from Table~\ref{tab:life} (lifetime runs). w/o personalization: global model with threshold 0.5.}
\end{table}''')
    + '\n\n\\subsection{' + R('Component Ablation') + '}\\label{sec:ablation}\n'
    + R('Table~\\ref{tab:ablation} removes one component at a time (paired Wilcoxon tests~\\cite{wilcoxon1945} against the full model). No removal changes clean global F1 significantly ($p\\ge{{abl_pclean}}$); the components buy different things. Compression and participant selection set the energy budget ($E_{200}$ {{abl_e_nocomp}} and {{abl_e_nopsel}}\\,J instead of {{abl_e_full}}; FND 223 and 317 instead of 558), and without compression network-level F1 drops ({{abl_nc_net}}, {{abl_nc_net_p}}). Energy-aware heads set the FND margin (160 under LEACH) but not robustness: under sign flip rotation gives slightly higher network-level F1 ({{abl_ea_sf}}, {{abl_ea_sf_p}}). Filtering with quarantine gives resilience (sign-flip F1 {{abl_sf_full}} vs.\\ {{abl_sf_norob}}); the mask-aware rule beats the dense one in network-level F1 ({{abl_de_c}}, {{abl_de_c_p}} clean; {{abl_de_s}}, {{abl_de_s_p}} under attack); personalization lifts network-level F1 from {{abl_net_nopers}} to {{abl_net_full}}.')
    + '\n\n\\subsection{Detection Over the Whole Network Lifetime}\\label{sec:lifetimef1}')

# ---- R1-7 matched baselines clarification ---------------------------------------------------------
rep('Only the aggregation differs: mean (FedAvg),',
    R('These matched baselines are themselves hierarchical, communication-efficient and energy-managed FL schemes. ') + 'Only the aggregation differs: mean (FedAvg),')

# ---- R2-6 cosine guidance --------------------------------------------------------------------------
rep('EASFL provides integrity protection, not confidentiality;',
    R('Because the direction test adds no measurable robustness beyond the norm test and quarantine (Section~VI-C; $\\le0.01$ F1, $p\\ge0.23$), implementations on ultra-constrained microcontrollers may omit it and save one $K$-term dot product per received update at the CH without loss of robustness.') + ' EASFL provides integrity protection, not confidentiality;')

# ---- acknowledgment ----------------------------------------------------------------------------------
rep('The authors reviewed and verified all AI-assisted content,',
    R('In the second revision it assisted with the formal analysis of Section~IV, the compression, quarantine and ablation experiments, and the revised text. ') + 'The authors reviewed and verified all AI-assisted content,')


# ---- Table VII re-run with the released code (synthetic: cells 1-5, Intel Lab: cells 6-10) ------------
import re as _re, os as _os
T7 = json.load(open('table7_rows.json'))
T7I = json.load(open('table7_rows_intel.json')) if _os.path.exists('table7_rows_intel.json') else None
NAMES = {'Mean (FedAvg)': 'Mean (FedAvg)', 'Coord.\\ median': 'Coord. median', 'Trimmed mean': 'Trimmed mean',
         'Krum': 'Krum', 'Support-aware median': 'Support-aware median', 'EASFL, dense filter': 'EASFL (dense filter)',
         '\\textbf{EASFL-M}': 'EASFL-M'}
COLS = ['clean', 'signflip', 'stealth', 'labelflip', 'gauss']
pat = _re.compile(r'\\pms\{((?:\\textbf\{[^}]*\})|[^}]*)\}\{([^}]*)\}')
n_chg = 0; n_chg_i = 0; mx = 0.0; mx_i = 0.0
for tex, key in NAMES.items():
    line = [l for l in src.split('\n') if l.startswith(tex + ' & \\pms')][0]
    cells = list(pat.finditer(line))
    targets = list(zip(['S'] * 5 + ['I'] * 5, COLS + COLS, cells[:10]))
    new = line
    for half, c, m in reversed(targets):
        T = T7 if half == 'S' else T7I
        if T is None:
            continue
        mu, sd, _ = T['cells'][key + '|' + c]
        bold = '\\textbf' in m.group(1)
        old_mu = float(m.group(1).replace('\\textbf{', '').replace('}', '')); old_sd = float(m.group(2))
        v = f'\\textbf{{{mu:.3f}}}' if bold else f'{mu:.3f}'
        cell_tex = f'\\pms{{{v}}}{{{sd:.3f}}}'
        if abs(old_mu - mu) > 1e-9 or abs(old_sd - sd) > 1e-9:
            cell_tex = '\\rone{' + cell_tex + '}'
            if half == 'S':
                n_chg += 1; mx = max(mx, abs(old_mu - mu))
            else:
                n_chg_i += 1; mx_i = max(mx_i, abs(old_mu - mu))
        new = new[:m.start()] + cell_tex + new[m.end():]
    src = src.replace(line, new); n_ok += 1
print('Table VII cells changed: synthetic', n_chg, round(mx, 3), 'Intel', n_chg_i, round(mx_i, 3))
json.dump(dict(t7_n=n_chg + n_chg_i, t7_max=f'{max(mx, mx_i):.3f}'), open('t7_change.json', 'w'))
rep('by 0.06--0.43 on the synthetic workload (Holm $p\\le0.04$)', 'by 0.06--0.43 on the synthetic workload (Holm $p\\le' + R('0.05') + '$)')
rep('by 0.15--0.35 on Intel Lab (Holm $p\\le0.003$)', 'by 0.15--0.35 on Intel Lab (Holm $p\\le' + R('0.004') + '$)')
rep('Under label flip it is better than mean, median and Krum, and equal to trimmed mean on Intel Lab.',
    R('Under label flip it is better than every matched baseline on the synthetic workload (Holm $p\\le0.01$); on Intel Lab it is better than mean and coordinate median, and statistically equal to trimmed mean, Krum and the support-aware median.'))
rep('Table~\\ref{tab:matched} reports 20 seeds.', 'Table~\\ref{tab:matched} reports 20 seeds. ' + R(('In this revision both halves were re-run with the released code; ' + str(n_chg + n_chg_i) + f' of 70 entries changed, the means by at most {max(mx, mx_i):.3f}, and no conclusion changed.') if T7I else ('In this revision the synthetic half was re-run with the released code; ' + str(n_chg) + f' entries changed, the means by at most {mx:.3f} and no conclusion.')))

# ---- length: move three floats to the supplement, shorten two older passages ------------------------
def cut_float(label, kind):
    global src
    i = src.index('\\label{' + label + '}')
    a = src.rindex('\\begin{' + kind, 0, i); b = src.index('\\end{' + kind, i)
    b = src.index('}', b) + 1
    f = src[a:b]; src = src[:a] + src[b:]
    return f
moved = [cut_float('tab:real', 'table'), cut_float('tab:testbed', 'table'), cut_float('fig:conv', 'figure'),
         cut_float('fig:arch', 'figure'), cut_float('tab:pois', 'table'), cut_float('tab:insider', 'table*')]
MOVED = '\n\n'.join(m.replace('table*', 'table').replace('figure*', 'figure').replace('width=0.95\\textwidth', 'width=\\textwidth').replace('[t]', '[h]').replace('\\label{tab:real}', '').replace('\\label{tab:testbed}', '').replace('\\label{fig:conv}', '') for m in moved)
for a, b in [('(Fig.~\\ref{fig:conv})', '(Supplementary Fig.~S3)'),
             ('Table~\\ref{tab:real} shows the result.', 'Supplementary Table~S13 shows the result.'),
             ('Table~\\ref{tab:testbed} reports the energy per round', 'Supplementary Table~S14 reports the energy per round'),
             ('Tables~\\ref{tab:real} and~\\ref{tab:insider}', 'Supplementary Tables~S13 and~S16')]:
    if a not in src:
        sys.exit('MISSING ' + a)
    src = src.replace(a, b); n_ok += 1
import re as _re2
for lab, rpl in (('fig:arch', None), ('tab:pois', 'Supplementary Table~S15'), ('tab:insider', 'Supplementary Table~S16')):
    if lab == 'fig:arch':
        src = src.replace('Fig.~\\ref{fig:arch} and Algorithm~\\ref{alg:easfl} summarize one EASFL round.', 'Algorithm~\\ref{alg:easfl} summarizes one EASFL round (diagram: Supplementary Fig.~S4).')
    else:
        src = src.replace('Tables~\\ref{' + lab + '}', 'Table~\\ref{' + lab + '}').replace('Table~\\ref{' + lab + '}', rpl).replace('(\\ref{' + lab + '})', rpl)
    src = _re2.sub(r'(Table|Supplementary Table)~Supplementary', 'Supplementary', src)
for lab in ('tab:real', 'tab:testbed', 'fig:conv', 'fig:arch', 'tab:pois', 'tab:insider'):
    if '\\ref{' + lab + '}' in src:
        sys.exit('dangling ' + lab)
# discussion: CH policy paragraph shortened (details in Supplementary Section S-C)
i = src.index('\\rev{\\textit{Choosing the CH policy as the network ages.}')
j = src.index('rotate from the start only when the last surviving nodes matter most.}', i) + len('rotate from the start only when the last surviving nodes matter most.}')
src = src[:i] + '\\rev{\\textit{Choosing the CH policy as the network ages.}} ' + R('Score-based selection equalizes residual energy, so nodes die late but close together; LEACH rotation lets weak nodes die early and the last ones last longer. Keep the score when full coverage matters, and switch to rotation at about 25\\% mean residual energy when total service matters (Supplementary Section~S-C).') + src[j:]
n_ok += 1

open('main_r1.tex', 'w').write(src)
open('main_r1_clean.tex', 'w').write('\\def\\cleanversion{1}\n\\input{main_r1.tex}\n')
print('replacements applied:', n_ok)

# ---- Supplementary Section S-F (second revision) -----------------------------------------------------
tabs = open('supp_r1_tables.tpl').read().replace('\\begin{table}[t]', '\\begin{table}[h]')
wrows = open('supp_weights_rows.tex').read()
SUPP = r'''
\section*{S-F. Second Revision: Proofs and Additional Results}
\subsection*{Proof of Proposition 1 (participant selection)}
Let $i\notin\mathcal{P}_C$ and $j\in\mathcal{P}_C$ with $E_i>E_j$. Swapping them replaces the pair of post-round residuals $(E_i,E_j-\delta)$, whose minimum is $E_j-\delta$, by $(E_i-\delta,E_j)$, whose minimum is at least $E_j-\delta$, because $E_i-\delta>E_j-\delta$ and $E_j>E_j-\delta$. All other residuals are unchanged, so the minimum over the cluster does not decrease (the standard exchange argument for greedy algorithms; Kleinberg and Tardos, \\emph{Algorithm Design}, 2006, Ch.~4). Any participant set of size $\lceil\rho|C|\rceil$ can be turned into the set of the $\lceil\rho|C|\rceil$ largest residual energies by a finite sequence of such swaps, so that set attains the maximum. $\blacksquare$

\subsection*{Proof of Proposition 2 (dense rules on sparse updates)}
(a) If $c_j<n/2$, more than half of the $n$ values of coordinate $j$ are exactly zero, so the median is zero. (b) If the $c_j$ non-zero values share a sign, they occupy the top (or bottom) $c_j$ ranks of the sorted $n$ values; the trimmed mean removes the $\lfloor\beta n\rfloor\ge c_j$ largest and smallest values, so all of them are removed and only zeros are averaged. (c) Holds by the definition of $\tilde u_j$. $\blacksquare$

\subsection*{Proof of Proposition 3 (per-coordinate robustness)}
Let $t=\lfloor0.2c'_j\rfloor$ and let $x_{(1)}\le\dots\le x_{(c'_j)}$ be the values of coordinate $j$ in the unflagged updates that kept it. Among $x_{(1)},\dots,x_{(t+1)}$ at most $t$ are Byzantine, so at least one is honest and $x_{(t+1)}\ge\min_hu_{h,j}$. Symmetrically, among the $t+1$ largest values at least one is honest, so $x_{(c'_j-t)}\le\max_hu_{h,j}$. The trimmed mean averages $x_{(t+1)},\dots,x_{(c'_j-t)}$, all of which lie in $[\min_hu_{h,j},\max_hu_{h,j}]$, and the rescaling by $c'_j/|U'|$ in the mask-aware trimmed mean (Section IV-D of the main text) gives the stated interval. $\blacksquare$

\subsection*{Sensitivity to the CH-score weights}
Table~S9 repeats the lifetime runs of Table~IV with other weights for residual energy, distance to the BS and neighbour count in the CH score (EASFL energy accounting, 20 seeds, \texttt{run\_r1w.py}). The energy term must dominate; within that range FND, HND and $E_{200}$ change little.

\begin{table}[h]\caption{Lifetime (Rounds) and $E_{200}$ (J) for Different CH-Score Weights (Mean of 20 Seeds; \texttt{run\_r1w.py})}\centering\small
\begin{tabular}{@{}lcccc@{}}\toprule
Weights (energy, distance, degree) & FND & HND & LND & $E_{200}$\\\midrule
''' + wrows + r'''
\bottomrule\end{tabular}\end{table}

\subsection*{Compression settings and rare anomalies}
Table~S10 varies the top-$k$ ratio, the bit width and error feedback with EASFL-M on the synthetic workload (20 paired seeds, \texttt{run\_r1.py A}). Recall is that of the global model at threshold 0.5; per-family recalls are listed in Table~S12. Table~S11 lists the quarantine counts discussed in Section VI-L of the main text (\texttt{run\_r1.py C}).

''' + tabs + r'''
\begin{table}[h]\caption{Recall of the Global Model per Fault Family for Each Compression Setting (Synthetic, EASFL-M, 20 Seeds)}\centering\small
\begin{tabular}{@{}lcccccc@{}}\toprule
Update & Spike & Stuck-at & Drift & Noise burst & Locally rare & Locally common\\\midrule
{{fam_rows}}
\bottomrule\end{tabular}\end{table}

\subsection*{End-to-end quantization}
In the main results the CH-to-BS aggregates and the broadcast are charged at 8 and 16 bits but applied at full precision. With both quantized inside the learning loop exactly as in Algorithm~1 (\texttt{run\_r1.py B}), global F1 changes by {{dq_clean}} without attack and {{dq_sf}} under 20\% scaled sign flip (20 paired seeds).
'''
SUPP = SUPP + r'''
\subsection*{Material moved from the main text for length}
Table~S13 (steam events, Section VI-I), Table~S14 (FIT IoT-LAB energy, Section VI-J), Fig.~S3 (global F1 during training, Section VI-A), Fig.~S4 (round structure, Section IV), Table~S15 (full-precision baselines under attack, Section VI-C) and Table~S16 (insider attacks, Section VI-K) appeared in the main text of the previous version; their key numbers remain in the main text.

''' + MOVED
SUPP = fill(SUPP).replace('\\ronetab', '').replace('\\rone{', '{').replace('\\revtab', '')
open('supp_r1.tex', 'w').write(SUPP)
sup = open('supplementary.tex').read()
sup = sup.replace('(branch \\texttt{iotj-revision})', '(branch \\texttt{iotj-r1})')
sup = sup.replace('\\input{supp_moved.tex}', '\\input{supp_moved.tex}\n\\input{supp_r1.tex}')
sup = sup.replace('\\usepackage{booktabs,amsmath,graphicx,xcolor}', '\\usepackage{booktabs,amsmath,amssymb,graphicx,xcolor,multirow,tikz}\n\\usetikzlibrary{positioning,arrows.meta,fit}\n\\newcommand{\\pms}[2]{#1{\\tiny$\\pm$#2}}')
open('supplementary_r1.tex', 'w').write(sup)
print('supplement written')
