#!/bin/bash
# Visual fixes queue in the fixed ChatGPT conversation (Gemini quota exhausted).
# Usage: scripts/queue_visual_fixes_chatgpt.sh [section:ID ...]   (default: the whole queue)
# Each result is saved to assets/storyboard_chatgpt/<section>/<ID>.png and copied to
# assets/storyboard/<section>/<ID>.png (the previous file is kept as <ID>_v3_antes_perrito.png once).
cd "$(dirname "$0")/.." || exit 1

BOOK_REFS="assets/storyboard_chatgpt/s6/S6-01.png,assets/storyboard/s1/S1-08.png"
FAMILY_REFS="assets/storyboard/characters/FAMILIA.png,assets/storyboard_chatgpt/s6/S6-00.png"
STYLE_REFS="assets/storyboard/s1/S1-08.png"
BOOK_EXTRA="Use exactly the same open book, the same blank cream left page with the same floral border, the same wooden table and framing as the first reference image; only the right-page illustration changes."

# section:ID:refs-kind
QUEUE=(
  "s1:S1-06:book" "s1:S1-07:close" "s4:S4-02:book" "s4:S4-04:book"
  "s7:S7-03:family" "s3:S3-01:family" "s1:S1-05:family" "s1:S1-12:family" "s2:S2-02:family"
  "s5:S5-03:family" "s9:S9-01:family" "s9:S9-02:family" "s9:S9-03:family" "s4:S4-05:family"
  "s9:S9-09:style"
)
if [ $# -gt 0 ]; then
  filtered=()
  for want in "$@"; do
    for item in "${QUEUE[@]}"; do
      [ "${item%:*}" = "$want" ] && filtered+=("$item")
    done
  done
  QUEUE=("${filtered[@]}")
fi

for item in "${QUEUE[@]}"; do
  sec="${item%%:*}"; rest="${item#*:}"; id="${rest%%:*}"; kind="${rest##*:}"
  case "$kind" in
    book)   refs="$BOOK_REFS"; extra="$BOOK_EXTRA" ;;
    close)  refs="assets/storyboard_chatgpt/s1/S1-06.png"; extra="Same illustration as the reference image (same Gabriel and Mary), shown as a close-up of the right page; the left page stays blank cream paper with the same floral border." ;;
    family) refs="$FAMILY_REFS"; extra="" ;;
    *)      refs="$STYLE_REFS"; extra="" ;;
  esac
  mkdir -p "assets/storyboard_chatgpt/$sec"
  [ -f "assets/storyboard_chatgpt/$sec/$id.png" ] && mv "assets/storyboard_chatgpt/$sec/$id.png" "assets/storyboard_chatgpt/$sec/${id}_prev_$(date +%H%M%S).png"
  SECTION=$sec SHOT=$id REF=$refs EXTRA="$extra" browser-use < scripts/chatgpt_generate.py 2>&1 | tail -2
  new="assets/storyboard_chatgpt/$sec/$id.png"
  dest="assets/storyboard/$sec/$id.png"
  if [ -f "$new" ]; then
    [ -f "$dest" ] && [ ! -f "assets/storyboard/$sec/${id}_v3_antes_perrito.png" ] && cp "$dest" "assets/storyboard/$sec/${id}_v3_antes_perrito.png"
    cp "$new" "$dest"
    echo "installed $dest"
  else
    echo "stopped: no image for $id; check the ChatGPT chat before retrying (a late image could be mislabeled)"
    exit 1
  fi
done
