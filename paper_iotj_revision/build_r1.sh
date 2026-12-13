#!/bin/bash
# Rebuilds everything for revision R1 (IoT-79393-2026) from the raw results.
set -e
cd "$(dirname "$0")/../simulator" && python3 summarize_r1.py > ../paper_iotj_revision/r1_summary.txt
cd ../paper_iotj_revision && python3 apply_r1.py
B=$(mktemp -d); cp -r . "$B"; cd "$B"
for f in main_r1 main_r1_clean supplementary_r1; do
  pdflatex -interaction=nonstopmode $f.tex >/dev/null || true
  bibtex $f >/dev/null 2>&1 || true
  pdflatex -interaction=nonstopmode $f.tex >/dev/null || true
  pdflatex -interaction=nonstopmode $f.tex | grep -E "^!|Output written|undefined" || true
done
OUT="$OLDPWD"
cp main_r1.aux "$OUT/"
cp main_r1.pdf "$OUT/EASFL_IoTJ_R1_marked.pdf"
cp main_r1_clean.pdf "$OUT/EASFL_IoTJ_R1_clean.pdf"
cp supplementary_r1.pdf "$OUT/EASFL_IoTJ_R1_supplementary.pdf"
cd "$OUT" && python3 response_r1.py
soffice --headless --convert-to pdf EASFL_IoTJ_R1_Response_to_Reviewers.docx >/dev/null 2>&1 || true
echo built
