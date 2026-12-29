#!/usr/bin/env bash
# Regenerates, in order, the images that need the final family/dog rules plus the pending ones.
# Run only when the Gemini image limit has reset (it activates the Gemini tab in Chrome, so do not run
# it while the storyboard viewer is in use on the same browser).
# Usage: ./scripts/queue_visual_fixes.sh [first_id]   e.g. ./scripts/queue_visual_fixes.sh S6-00
set -u
cd "$(dirname "$0")/.."
START="${1:-}"
QUEUE=(
  "characters:FAMILIA_C" "s1:S1-06" "s1:S1-07" "s4:S4-02" "s4:S4-04" "s6:S6-00" "s7:S7-03" "s3:S3-01" "s1:S1-05" "s1:S1-12"
  "s2:S2-02" "s5:S5-03" "s9:S9-01" "s9:S9-02" "s9:S9-03" "s4:S4-05"
  "s6:S6-01" "s6:S6-02" "s6:S6-03" "s6:S6-04" "s6:S6-05" "s6:S6-06" "s6:S6-07" "s6:S6-08" "s6:S6-09" "s6:S6-10" "s6:S6-11" "s6:S6-12"
)
started=false; [ -z "$START" ] && started=true
for pair in "${QUEUE[@]}"; do
  sec="${pair%%:*}"; shot="${pair##*:}"
  [ "$shot" = "$START" ] && started=true
  $started || continue
  echo "=== $shot"
  if [ -f "assets/storyboard/$sec/$shot.png" ] && [ ! -f "assets/storyboard/$sec/${shot}_v3_antes_perrito.png" ]; then
    cp "assets/storyboard/$sec/$shot.png" "assets/storyboard/$sec/${shot}_v3_antes_perrito.png"
  fi
  out=$(SECTION="$sec" SHOT="$shot" browser-use < scripts/gemini_generate.py 2>&1 | tail -2)
  echo "$out"
  if echo "$out" | grep -q "LIMIT_REACHED"; then echo "limit reached: stop here and resume later with ./scripts/queue_visual_fixes.sh $shot"; exit 2; fi
  [ "$shot" = "FAMILIA_C" ] && cp assets/storyboard/characters/FAMILIA_C.png assets/storyboard/characters/FAMILIA.png
done
echo "done; now run: .venv/bin/python scripts/upscale.py && .venv/bin/python scripts/build_storyboard_view.py --day 2"
