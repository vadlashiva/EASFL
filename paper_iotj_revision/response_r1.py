"""Builds the point-by-point response for IoT-79393-2026 (R1) as a Word file.
Numbers come from r1_numbers.json, the same file that fills the manuscript."""
import json
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

N = json.load(open('r1_numbers.json'))
N.update(json.load(open('t7_change.json')))
N.setdefault('L:tab:real', 'S13 (supplement)'); N.setdefault('L:tab:testbed', 'S14 (supplement)'); N.setdefault('L:tab:insider', 'S16 (supplement)'); N.setdefault('L:tab:pois', 'S15 (supplement)'); N.setdefault('L:tab:life', 'S17 (supplement)')
import re
for m in re.finditer(r'\\newlabel\{([^}]+)\}\{\{([^}]*)\}', open('main_r1.aux').read()):
    N['L:' + m.group(1)] = re.sub(r'\\mbox\s*\{', '', m.group(2)).replace('}', '').replace('{', '')


def f(t):
    for k, v in N.items():
        t = t.replace('{{' + k + '}}', str(v))
    assert '{{' not in t, t[t.index('{{'):][:40]
    return t.replace('$+$', '+').replace('$-$', '−').replace('$p<0.001$', 'p < 0.001').replace('$', '')


d = Document()
st = d.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(11)
st.element.rPr.rFonts.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia', 'Times New Roman')
for s in d.sections:
    s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2.0)


def para(t, bold=False, italic=False, size=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY, color=None, space=6):
    p = d.add_paragraph(); p.alignment = align; p.paragraph_format.space_after = Pt(space)
    r = p.add_run(f(t)); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = RGBColor(*color)
    return p


def comment(tag, text):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; p.paragraph_format.space_after = Pt(4)
    r = p.add_run(tag + ' '); r.bold = True
    r2 = p.add_run(text); r2.italic = True


def resp(text, changes=None):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; p.paragraph_format.space_after = Pt(4)
    r = p.add_run('Response: '); r.bold = True
    p.add_run(f(text))
    if changes:
        p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; p.paragraph_format.space_after = Pt(10)
        r = p.add_run('Changes: '); r.bold = True; r.font.color.rgb = RGBColor(0, 0, 160)
        p.add_run(f(changes))


para('Response to the Reviewers', bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space=2)
para('Manuscript IoT-79393-2026: “EASFL: Energy-Aware Federated Anomaly Detection in Wireless Sensor Networks With Mask-Aware Robust Aggregation”', italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space=2)
para('Shiva Kumar V and Choupiri Shivakeshi, Department of CSE, Kishkinda University, Ballari, India', align=WD_ALIGN_PARAGRAPH.CENTER, space=12)

para('Dear Prof. Alzubi and Reviewers,', space=6)
para('We thank the Associate Editor and both reviewers for their careful reading. Reviewer 2 found that the previous round’s concerns had been resolved and listed minor corrections; Reviewer 1 asked for sharper novelty, formal definitions and further analyses. We have addressed every comment. The main changes are:')
for b in ['a “What is new” statement and a component ablation table (new Table {{L:tab:ablation}}) that isolate the contribution of each mechanism;',
          'a formal per-round optimization problem for cluster-head and participant selection, per-role energy equations and an explicit battery model, a proposition for participant selection (proofs in a new Supplementary Section S-F), and a sensitivity analysis of the CH-score weights;',
          'a formal treatment of the compressed updates (error-feedback identity and contraction bound) and a compression sweep with recall on rare fault families (new Supplementary Tables S10 and S12);',
          'equations and three propositions with proofs for the mask-aware aggregation EASFL-M, a formal definition and decomposition of the network-level F1-score, and a new analysis of false quarantine under non-IID data and collusion (new Section {{L:sec:falseq}} and Supplementary Table S11);',
          'a rewritten Algorithm 1 that matches the implementation line by line, an end-to-end quantization check, the five suggested references, and all corrections listed by Reviewer 2.']:
    p = d.add_paragraph(style='List Bullet'); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; p.add_run(f(b))
para('To keep the length close to that of the previous version, six floats moved to the supplement with their key numbers kept in the text: the steam-event table (now S13), the FIT IoT-LAB energy table (S14), the training-curve figure (Fig. S3), the round diagram (Fig. S4, superseded by the rewritten Algorithm 1), the full-precision attack table (S15), the insider-attack table (S16) the lifetime table (S17, whose key numbers also appear in the new ablation Table {{L:tab:ablation}}) and the figure of F1 against the fraction of attackers (Fig. S5); Section VI-F was condensed because Section VI-G repeats its comparison with matched baselines. The CH-policy and lifetime-detection discussions were shortened (details in Supplementary Sections S-C and S-E).', space=8)
para('Every mathematical tool used in the new analysis is attributed in the text: the first-order radio model (Heinzelman et al.), facility location (Drezner and Hamacher), the exchange argument (Kleinberg and Tardos), uniform quantization error (Widrow and Kollár), the top-k contraction lemma and error feedback (Stich et al.; Karimireddy et al.), the coordinate-wise median and trimmed mean (Yin et al.), the F1-score (van Rijsbergen), the Jaccard index (Jaccard), and the Wilcoxon signed-rank test, Holm correction and bootstrap confidence intervals (Wilcoxon; Holm; Efron and Tibshirani). Results that follow directly from definitions are proved in full in Supplementary Section S-F.', space=8)
para('All changes are shown in blue in the marked manuscript. Changes from the previous round are now in black. All new experiments use 20 paired seeds and are produced by scripts released with the code (simulator/run_r1.py, run_r1w.py and summarize_r1.py on branch iotj-r1 of https://github.com/vadlashiva/EASFL). Section, table and equation numbers below refer to the revised manuscript.', space=12)

para('Associate Editor', bold=True, size=12)
comment('AE:', 'I encourage you to follow the concerns raised by the reviewers to further improve and enhance the scientific quality of your manuscript.')
resp('Thank you. We have answered every comment of both reviewers below and revised the manuscript accordingly.')

para('Reviewer 1', bold=True, size=12)
comment('R1-1:', 'The authors should clearly distinguish the methodological novelty of EASFL from existing hierarchical federated learning, energy-aware client selection, communication-efficient model compression, and Byzantine-resilient aggregation frameworks for wireless sensor networks. The individual and combined contributions of the proposed mechanisms should be established.')
resp('We agree that the novelty had to be stated more sharply. We now say explicitly which building blocks are known and where the contribution lies: (i) EASFL-M is, to our knowledge, the first Byzantine-robust aggregation rule that treats coordinates dropped by top-k sparsification as missing rather than zero; Proposition 2 shows why dense rules misread honest sparse updates, and Table {{L:tab:matched}} shows the consequence. (ii) The protocol defends the energy-aware head selection itself (energy bound and member audit), which energy-aware FL schemes do not, although such selection invites false battery reports. (iii) The evaluation couples detection with node deaths through the network-level F1-score. The comparison with related work remains in Table I. To establish the individual and combined contributions we added a component ablation (Table {{L:tab:ablation}}, 20 paired seeds). Without attack no removal changes global F1 significantly (p ≥ {{abl_pclean}}); the components differ in what else they provide. Compression and participant selection provide the lifetime (without them E200 rises from {{abl_e_full}} J to {{abl_e_nocomp}} J and {{abl_e_nopsel}} J, and FND falls from 558 to 223 and 317 rounds); energy-aware head selection provides the first-node-death margin (FND 558 vs. 160), though under sign flip LEACH rotation gives a slightly higher network-level F1, which we now report as a trade-off; robust filtering with quarantine provides resilience (F1 under 20% sign flip {{abl_sf_full}} vs. {{abl_sf_norob}}); the mask-aware rule raises network-level F1 over the dense filter and avoids its false quarantine of honest nodes ({{fq_m_05}}% vs. {{fq_d_05}}% of honest node-rounds); and personalization raises network-level F1 from {{abl_net_nopers}} to {{abl_net_full}}. No single component delivers more than one of these gains.',
     'Section I, new paragraph “What is new”; Section {{L:sec:ablation}} and Table {{L:tab:ablation}} (new).')

comment('R1-2:', 'The energy-aware cluster-head and participant selection strategies require a rigorous mathematical formulation.')
resp('We now formulate the per-round selection as an optimization problem, Eq. ({{L:eq:opt}}): choose the heads and the participant sets to maximize the minimum residual energy after the round, subject to the number of heads, their 20 m separation and the participation ratio, with the per-role costs of the new Eq. ({{L:eq:roles}}). We explain why this max–min facility-location problem is not solved exactly in every round and how the score ({{L:eq:score}}) approximates it: its three terms track the three determinants of the CH cost relative to the head’s reserve. For participant selection we prove (Proposition 1) that choosing the members with the largest residual energy is optimal for ({{L:eq:opt}}) when members pay the same participation cost, and we show that this cost varies by less than {{dvar}}% across members. Finally, a new sweep of the weights (0.5, 0.3, 0.2) (Supplementary Table S9, 20 seeds) shows that FND stays between {{w_fnd_lo}} and {{w_fnd_hi}} rounds for energy weights of 0.4 or more, falls to {{w_fnd_eq}} with equal weights and to {{w_fnd_d}} with distance only.',
     'Section III-A, Eq. ({{L:eq:roles}}); Section IV-A, Eq. ({{L:eq:opt}}); Section IV-B, Proposition 1 (proof in new Supplementary Section S-F); Supplementary Table S9 (new).')

comment('R1-3:', 'The proposed top-k sparsification, 8-bit quantization, and error-feedback mechanism requires further technical clarification. The authors should explain how sparsification ratios and quantization scales are selected, how residual errors accumulate, and whether compression introduces instability or disproportionately suppresses features associated with rare anomalies.')
resp('Section IV-C now (a) states that the scale is chosen per update from its largest kept entry, so nothing is clipped and each kept entry errs by at most half a quantization step; (b) gives the error-feedback identity, Eq. ({{L:eq:ef}}): the sum of transmitted updates equals the sum of local updates minus the current residual, so unsent coordinates are delayed, not lost, and errors never accumulate beyond the residual; (c) proves the contraction bound ‖v − C(v)‖² ≤ (1 − γ)‖v‖² with γ ≈ 0.10, the condition under which error-feedback SGD converges at the rate of uncompressed SGD (Stich et al.; Karimireddy et al., added). The same contraction bounds the residual by about 18.5 times the largest local update; measured, its norm is {{res_ratio}} times that of the current update on average. (d) A new compression sweep (Supplementary Tables S10 and S12, 20 seeds) varies the ratio (5%, 10%, 20%, dense), the bit width (4, 8, 16) and error feedback, and reports recall per fault family and on locally rare fault families (less than 10% of a node’s own faults). Recall on rare families is {{rare_k10}} with top-10% 8-bit updates against {{rare_dense}} with dense updates{{fam_clause}}, so compression does not suppress rare anomalies. Within 5–20% and 4–16 bits, global F1 changes by at most {{max_kb}} (p ≥ {{p_min_kb}}); {{ef_sentence_resp}} We keep 10% and 8 bits as a margin, because member uploads are only 3% of the energy and smaller settings would save at most {{save}}% of E200.',
     'Section IV-C, new paragraph and Eq. ({{L:eq:ef}}); Supplementary Tables S10 and S12 (new).')

comment('R1-4:', 'The mask-aware aggregation mechanism (EASFL-M) should be mathematically defined and theoretically justified.')
resp('EASFL-M is now defined by numbered equations: the support, the per-coordinate reference, the support-restricted cosine test, Eq. ({{L:eq:mcos}}), and the mask-aware trimmed mean, Eq. ({{L:eq:mtm}}). We added two propositions with proofs. Proposition 2 shows that the dense coordinate-wise median is zero on every coordinate kept by fewer than half of the updates, and that the dense trimmed mean discards same-signed sparse values; we measured that {{frac_minor}}% of the coordinates an honest update carries are in this situation, which explains why the dense filter quarantines honest heterogeneous nodes. Proposition 3 shows that the mask-aware trimmed mean stays within the range of the honest values of a coordinate as long as attackers hold at most 20% of the updates that carry it, and identifies colluders who share a support as the remaining gap, which the support-collusion test closes. We also show that a sign-flipped update is flagged for every scaling factor.',
     'Section IV-D, Eqs. ({{L:eq:mcos}}) and ({{L:eq:mtm}}), Propositions 2 and 3 (proofs in Supplementary Section S-F).')

comment('R1-5:', 'The reputation-based quarantine and two-tier robust aggregation mechanisms require stronger adversarial analysis. The authors should investigate whether legitimate clients with highly non-IID sensor observations may be incorrectly quarantined and whether coordinated attackers can manipulate reputation scores, cluster-head decisions, or aggregation outcomes.')
resp('We added a dedicated analysis (Section {{L:sec:falseq}}, Supplementary Table S11, 20 seeds) that counts the node-rounds honest nodes spend in quarantine. Under EASFL-M this is {{fq_m_01}}% at strong heterogeneity (α = 0.1), {{fq_m_05}}% at the default (α = 0.5) and {{fq_m_10}}% near IID (α = 10), against {{fq_d_01}}%, {{fq_d_05}}% and {{fq_d_10}}% for the dense filter, the false flags predicted by Proposition 2; strongly non-IID nodes are therefore not excluded by the mask-aware rule. Under 20% sign-flip attackers, attackers spend {{tq_m_sf}}% of their node-rounds in quarantine and honest nodes {{fq_m_sf}}% (dense filter: {{tq_d_sf}}% and {{fq_d_sf}}%). Attackers cannot raise another node’s suspicion score directly; their only lever is the reference that honest updates are compared with. Coordinated attackers that share a support pull exactly this lever: without the support-collusion test they raise honest quarantine to {{fq_ct}}% while being quarantined {{tq_ct}}% of the time themselves; with the test these figures are {{fq_ct_st}}% and {{tq_ct_st}}%. Manipulation of cluster-head decisions (false full-battery reports) and of aggregation outcomes (compromised heads flipping aggregates) was already evaluated in Section {{L:sec:insider}} and Table {{L:tab:insider}}, with the energy bound and member audit as defences; Algorithm 1 now shows where these checks run.',
     'Section {{L:sec:falseq}} (new); Supplementary Table S11 (new); Algorithm 1.')

comment('R1-6:', 'The proposed network-level F1-score is an interesting contribution but requires a more rigorous definition.')
resp('Thank you. The metric is now Definition 1 with Eq. ({{L:eq:netf1}}): network-level true positives and false positives are summed over live nodes, and the false negatives add every anomalous window of a dead node. We also derive its decomposition, Eq. ({{L:eq:netdec}}): network precision equals live-node precision, network recall equals κ times live-node recall, where κ is the share of anomalies on live nodes, so F1net ≤ F1live with equality if and only if κ = 1, and F1net increases with κ. κ equals coverage when anomalies are spread evenly. The metric therefore separates detection quality from the coverage lost to battery depletion.',
     'Section V, Definition 1, Eqs. ({{L:eq:netf1}}) and ({{L:eq:netdec}}).')

comment('R1-7:', 'The experimental evaluation should include stronger comparisons with established energy-aware federated learning, hierarchical aggregation, robust FL, and communication-efficient distributed anomaly detection methods. In particular, the reported advantages should be evaluated against baselines with comparable compression, participation, and energy-management mechanisms.')
resp('These comparisons are in Section {{L:sec:matched}} and Table {{L:tab:matched}}, which Reviewer 2 also discussed. Every baseline there uses exactly EASFL’s top-10% 8-bit compression with error feedback, energy-aware participant selection, energy-aware cluster-head selection, 8-bit CH-to-BS and 16-bit broadcast, so traffic and energy are identical and only the aggregation differs: mean (hierarchical FedAvg), coordinate median, trimmed mean, Krum, a support-aware median, the dense filter and EASFL-M, all with 20 paired seeds, Wilcoxon tests and Holm correction. In this revision we re-ran Table {{L:tab:matched}} on both data sets with the released code; {{t7_n}} of 70 entries changed, the means by at most {{t7_max}}. This check also corrected one statement: on Intel Lab under label flip, EASFL-M is better than mean and coordinate median but statistically equal to trimmed mean, Krum and the support-aware median (we had previously listed Krum among the rules it beats). These matched baselines are themselves hierarchical, communication-efficient, energy-managed FL schemes; the text now says so. The energy-management components are compared separately against LEACH rotation and full participation (Tables {{L:tab:life}} and {{L:tab:ablation}}), and FedAvg-LEACH is hierarchical FedAvg over LEACH clusters. We state openly that, with matched settings, the energy and lifetime gains come from compression, participation and head selection, which a FedAvg baseline with the same settings shares, while EASFL-M contributes robustness under attack and on heterogeneous real data.',
     'Section {{L:sec:matched}}, one added sentence; Table {{L:tab:ablation}} (new).')

comment('R1-8:', 'The claimed improvements in network lifetime and energy consumption require a more comprehensive energy analysis. The authors should specify the radio energy model, transmission and reception costs, local training energy, clustering overhead, and battery characteristics.')
resp('Section III-A now gives the per-round energy of each role, Eq. ({{L:eq:roles}}): a participating member, a non-participating member and a cluster head, including control packets for clustering (advertisement and joins), training (n_s e_s), uploads, CH reception and aggregation (E_DA), the CH uplink and reception of the broadcast. The first-order radio model, Eq. (1), its constants and the training energy are in Table {{L:tab:params}}. We give worked numbers: a participating member spends {{e_part}} mJ per round under EASFL against {{e_part_fp}} mJ under hierarchical FedAvg, and a typical cluster head {{e_ch}} mJ against {{e_ch_fp}} mJ. The battery model is now explicit: an ideal energy reservoir without rate-capacity or recovery effects, self-discharge or harvesting; idle listening and sleep are not charged in the simulator but are included in the hardware measurement (Section {{L:sec:testbed}}). The energy breakdown by component (broadcast 44%, training 20%, CH uplink 16%, clustering control 14%, member uploads 3%) is in Section {{L:sec:extra}} and Supplementary Table S5, and the FIT IoT-LAB measurement (Table {{L:tab:testbed}}) checks the model on real IEEE 802.15.4 radios.',
     'Section III-A, Eq. ({{L:eq:roles}}) and battery model.')

comment('R1-9:', 'A comprehensive ablation and deployment-oriented evaluation is necessary to isolate the contributions of energy-aware selection, sparse quantized updates, mask-aware aggregation, reputation-based quarantine, and local personalization.')
resp('Table {{L:tab:ablation}} (new) removes each of these components in turn under identical seeds and reports global F1 clean and under 20% sign flip, network-level F1, E200 and FND; see also our answer to R1-1. The deployment-oriented evaluation consists of the Intel Lab deployment with real readings and layout (Table {{L:tab:intel}}), physically recorded steam events (Table {{L:tab:real}}), the FIT IoT-LAB hardware measurement (Table {{L:tab:testbed}}), compromised cluster heads and colluders (Section {{L:sec:insider}}), the false-quarantine analysis (Section {{L:sec:falseq}}) and the end-to-end quantization check (Section V).',
     'Section {{L:sec:ablation}} and Table {{L:tab:ablation}} (new).')

comment('R1-10:', 'The authors may consider citing the following relevant works: “An Energy-Efficient Privacy-Preserving Framework for Intrusion Detection in the Internet of Vehicles”, “FedIoV…”, “Resilient and Privacy-Preserving Intrusion Detection Framework for Internet of Vehicles…”, “Explainable Edge–Cloud Federated Intrusion Detection System for Electric Vehicles…”, and “SATI…”.')
resp('Thank you for the suggestions. We read the five works and added them to Related Work in a new paragraph on federated intrusion and anomaly detection in vehicular and transit systems, explaining how each relates to EASFL: FLITE (energy-aware client and power scheduling), FedIoV (two-stage robust aggregation), AXLE (differential privacy at roadside units and edge servers), HAMID (hierarchical aggregation with learned participant selection) and SATI (delay-aware sensor anomaly detection). We also state the difference: these systems run on vehicles, roadside units and transit fleets, while EASFL targets battery-limited sensor nodes and robust aggregation on sparsified updates.',
     'Section II, new paragraph; five new references.')

comment('R1-11:', 'Fix all typos.')
resp('We proofread the whole manuscript, corrected the items listed by Reviewer 2, made the seed counts consistent, replaced hard-coded equation and section references by labels, and corrected one imprecise statement: the mask-aware trimmed mean equals the plain mean of the sparse updates only without trimming (Section IV-D).')

comment('R1-12:', 'Double check the algorithm 1.')
resp('Thank you; this check found real discrepancies. The previous Algorithm 1 described the dense filter rather than EASFL-M, omitted the suspicion update and quarantine, the support-collusion test, the member audit and the energy bound, and did not show the fallback rule at the BS. The rewritten Algorithm 1 follows the implementation line by line, defines every variable, references the equations it uses, gives the payload of each transmission, and marks the optional defences of Section IV-E. While checking it we also found that the simulator charged the 8-bit CH-to-BS aggregates and the 16-bit broadcast but applied them at full precision inside the learning loop. We now quantize them exactly as in Algorithm 1 and report the effect: global F1 changes by {{dq_clean}} without attack and {{dq_sf}} under 20% sign flip (20 paired seeds), so the published results stand; Section V states this.',
     'Algorithm 1 (rewritten); Section V, end-to-end quantization check; Supplementary Section S-F.')

para('Reviewer 2', bold=True, size=12)
comment('R2-0:', 'This revised manuscript substantially strengthens both the methodological rigor and empirical validation of EASFL…')
resp('We thank the reviewer for the detailed and positive assessment of the previous revision.')
comment('R2-1:', 'Table VI still displays 3.570±0.032 in the F1 global column for EASFL-M. Please correct this to 0.570±0.032.')
resp('In our LaTeX source and in the PDF we submitted, this entry reads 0.570 ± 0.032. We believe the “3” arose when the bold ± sign was converted (the same conversion appears to have changed “31 m” into “311” and dropped the “7” in comment 3). To prevent this, the bold table entries are now typeset with a plain ± sign, and we checked the text layer of the new PDF.', 'Table VI.')
comment('R2-2:', 'Section V states “over five seeds” and Table II lists 5, whereas Tables III–VII and Section VI report 20 seeds (with 10 seeds for Fig. 4, Table VIII, and Table X).')
resp('Corrected. Section V now states that all results are means over 20 seeds unless stated otherwise, lists the exceptions (10 seeds for the poisoning figure, the direction-test check and the steam-event and insider-attack tables; 5 seeds for the 30% attack columns of Section {{L:sec:matched}}), Table II lists 20 seeds, and the sentence “Table VI reports five seeds” in the Intel Lab section now reads 20 seeds. Supplementary tables state their seed counts in their captions.', 'Section V, Table {{L:tab:params}}, Section {{L:sec:intel}}.')
comment('R2-3:', 'Section VI-J: “…(18 and 33 rounds against at most and 29 for the other schemes)”. Please restore the missing FND comparator value.')
resp('The source reads “against at most 7 and 29”; the 7 is present in our PDF and was lost in conversion. We checked the new PDF.', 'Section {{L:sec:testbed}} (checked).')
comment('R2-4:', 'Section VI-E: “40.5×311” should be 40.5×31 m.')
resp('The source reads 40.5 × 31 m; the thin space before “m” was apparently converted into a “1”. We checked the new PDF.', 'Section {{L:sec:intel}} (checked).')
comment('R2-5:', 'Cross-reference “Section IV” → “Section IV-A”; missing closing parenthesis after Supplementary Table S6; ± instead of + in Tables VIII and X.')
resp('The cross-reference now reads Section IV-A. The parenthesis and the ± signs are present in our source and PDF (Tables {{L:tab:real}} and {{L:tab:insider}} use ±); we re-checked them in the new PDF.', 'Section IV-E; Tables {{L:tab:real}} and {{L:tab:insider}} (checked).')
comment('R2-6:', 'Consider adding a sentence in Section VII noting that implementations targeting ultra-constrained microcontrollers may safely omit the cosine check.')
resp('Thank you, added. Section VII now notes that, because the direction test adds no measurable robustness beyond the norm test and quarantine (≤ 0.01 F1, p ≥ 0.23), implementations on ultra-constrained microcontrollers may omit it and save one dot product per received update at the CH.', 'Section VII, Threat model.')

para('We hope the revised manuscript meets the reviewers’ expectations, and we thank them again for their constructive comments.', space=8)
para('Sincerely,\nShiva Kumar V (corresponding author) and Choupiri Shivakeshi', align=WD_ALIGN_PARAGRAPH.LEFT)
d.save('EASFL_IoTJ_R1_Response_to_Reviewers.docx')
print('ok')
