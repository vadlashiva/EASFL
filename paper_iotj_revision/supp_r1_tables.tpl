\begin{table}[t]
\caption{\rone{Compression Settings: Global F1, Recall on Locally Rare Fault Families, Traffic and Energy (Synthetic, EASFL-M, Mean Over 20 Seeds)}}\label{tab:compress}
\centering\scriptsize\setlength{\tabcolsep}{2.6pt}\ronetab
\begin{tabular}{@{}lcccccc@{}}
\toprule
Update & Bits/upload & F1 (G) & Rare rec. & Min fam.\ rec. & Mbit & $E_{200}$ (J)\\
\midrule
{{comp_rows}}
\bottomrule
\end{tabular}

\vspace{1mm}\parbox{\columnwidth}{\scriptsize Rare rec.: recall of the global model on anomalies whose fault family makes up less than 10\% of that node's own fault mix; Min fam.\ rec.: lowest recall over the four fault families. EF: error feedback.}
\end{table}

\begin{table}[t]
\caption{\rone{Node-Rounds in Quarantine (\%) Over 200 Rounds, Synthetic Workload (Mean Over 20 Seeds)}}\label{tab:falseq}
\centering\scriptsize\setlength{\tabcolsep}{3pt}\ronetab
\begin{tabular}{@{}lcccc@{}}
\toprule
Setting & \multicolumn{2}{c}{Honest nodes} & \multicolumn{2}{c}{Attackers}\\
 & Dense filter & EASFL-M & Dense filter & EASFL-M\\
\midrule
Clean, $\alpha=0.1$ (strongly non-IID) & {{fq_d_01}} & {{fq_m_01}} & -- & --\\
Clean, $\alpha=0.5$ (default) & {{fq_d_05}} & {{fq_m_05}} & -- & --\\
Clean, $\alpha=10$ (near IID) & {{fq_d_10}} & {{fq_m_10}} & -- & --\\
20\% scaled sign flip & {{fq_d_sf}} & {{fq_m_sf}} & {{tq_d_sf}} & {{tq_m_sf}}\\
20\% colluders, no support test & -- & {{fq_ct}} & -- & {{tq_ct}}\\
20\% colluders, support test & -- & {{fq_ct_st}} & -- & {{tq_ct_st}}\\
\bottomrule
\end{tabular}
\end{table}

