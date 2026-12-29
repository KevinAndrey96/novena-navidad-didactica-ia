#!/bin/bash
# Generates the gozo book images (S6-02..S6-12) in the fixed ChatGPT conversation.
# Usage: scripts/queue_gozos_chatgpt.sh [S6-04 S6-05 ...]  (default: S6-02..S6-12)
cd "$(dirname "$0")/.." || exit 1
shots=("$@")
if [ ${#shots[@]} -eq 0 ]; then shots=(S6-02 S6-03 S6-04 S6-05 S6-06 S6-07 S6-08 S6-09 S6-10 S6-11 S6-12); fi
REFS="assets/storyboard_chatgpt/s6/S6-01.png,assets/storyboard/s1/S1-08.png"
EXTRA_TXT="Use exactly the same open book, the same blank cream left page with the same floral border, the same wooden table and framing as the first reference image; only the right-page illustration changes."
for s in "${shots[@]}"; do
  out="assets/storyboard_chatgpt/s6/$s.png"
  [ -f "$out" ] && mv "$out" "assets/storyboard_chatgpt/s6/${s}_prev_$(date +%H%M%S).png"
  SECTION=s6 SHOT=$s REF=$REFS EXTRA="$EXTRA_TXT" browser-use < scripts/chatgpt_generate.py 2>&1 | tail -2
done
