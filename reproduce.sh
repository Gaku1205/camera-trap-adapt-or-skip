#!/usr/bin/env bash
# Re-run every experiment from the saved BioCLIP 2 features, then redraw the figures.
# Takes a few minutes on a laptop CPU. No GPU needed.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p results
for split in dev30 holdout34 wellington150; do
  for mode in recent cum; do
    tmp=$(mktemp -d)
    (cd "$tmp" && python "$OLDPWD/src/adapt_or_skip.py" "$OLDPWD/data/bioclip_${split}.npz" "$mode" > "$OLDPWD/results/${split}_${mode}.log")
    mv "$tmp/bio_${mode}.json" "results/${split}_${mode}.json"
    rm -rf "$tmp"
  done
done
python src/analyze.py
