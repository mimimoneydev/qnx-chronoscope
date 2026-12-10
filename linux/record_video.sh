#!/usr/bin/env bash
# Stage 7: record the QEMU/QNX 8.0 window and append it to the demo MP4.
# Usage: bash linux/record_video.sh [existing-clip.mp4] [seconds]
# Default: record 20 s from $DISPLAY into evidence/qnx-boot.mp4.
# Output: evidence/chronoscope-demo-qnx.mp4 (must stay under 180 s).
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EVIDENCE="$REPO/evidence"
mkdir -p "$EVIDENCE"
CLIP="${1:-$EVIDENCE/qnx-boot.mp4}"
SECS="${2:-20}"
BASE="$REPO/demo/chronoscope-demo.mp4"
OUT="$EVIDENCE/chronoscope-demo-qnx.mp4"

if [ ! -f "$BASE" ]; then
  echo "ERROR: $BASE missing — clone/copy the full repo first." >&2
  exit 2
fi

# If footage was recorded elsewhere, keep a copy as the canonical QNX clip so
# evidence/SUMMARY.md can see it.
if [ -f "$CLIP" ] && [ "$CLIP" != "$EVIDENCE/qnx-boot.mp4" ] \
   && [ ! -f "$EVIDENCE/qnx-boot.mp4" ]; then
  cp "$CLIP" "$EVIDENCE/qnx-boot.mp4"
  CLIP="$EVIDENCE/qnx-boot.mp4"
fi

if [ ! -f "$CLIP" ]; then
  if [ -z "${DISPLAY:-}" ]; then
    echo "ERROR: no \$DISPLAY and no clip supplied." >&2
    echo "       On a headless VM: sudo apt install -y xvfb" >&2
    echo "       xvfb-run -s '-screen 0 1920x1080x24' bash linux/record_video.sh" >&2
    exit 2
  fi
  echo "== Recording ${SECS}s of the QEMU window from ${DISPLAY} =="
  echo "   Start the QNX demo (LINUX_RUNBOOK.md Stage 5) in the next ${SECS}s."
  ffmpeg -y -loglevel error -f x11grab -framerate 30 \
    -video_size "${VIDEO_SIZE:-1920x1080}" -draw_mouse 0 \
    -i "${DISPLAY}" -t "$SECS" -c:v libx264 -preset veryfast \
    -crf 20 -pix_fmt yuv420p "$CLIP"
else
  echo "== Using existing clip: $CLIP =="
fi

NORMALISED="$(mktemp /tmp/chronoscope-qnx-clip-av.XXXXXX.mp4)"
trap 'rm -f "$NORMALISED"' EXIT
echo "== Normalising clip to 1920x1080/30fps with silent AAC =="
ffmpeg -y -loglevel error -i "$CLIP" \
  -f lavfi -i anullsrc=r=44100:cl=mono \
  -vf "scale=1920:1080,fps=30,format=yuv420p" -shortest \
  -c:v libx264 -preset medium -crf 20 \
  -c:a aac -b:a 128k -ar 44100 -ac 1 \
  "$NORMALISED"

echo "== Appending to the checked-in demo video =="
# The concat filter requires identical stream parameters, so normalise BOTH
# inputs (the checked-in base video's audio rate may differ from the clip's).
ffmpeg -y -loglevel error -i "$BASE" -i "$NORMALISED" \
  -filter_complex \
    "[0:v]scale=1920:1080,fps=30,setsar=1,format=yuv420p[v0];\
     [1:v]scale=1920:1080,fps=30,setsar=1,format=yuv420p[v1];\
     [0:a]aresample=48000,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[a0];\
     [1:a]aresample=48000,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[a1];\
     [v0][a0][v1][a1]concat=n=2:v=1:a=1[outv][outa]" \
  -map "[outv]" -map "[outa]" \
  -c:v libx264 -preset medium -crf 20 -c:a aac -b:a 128k -ar 48000 -ac 2 \
  -movflags +faststart "$OUT"

if command -v ffprobe >/dev/null 2>&1; then
  DUR="$(ffprobe -v error -show_entries format=duration \
        -of default=noprint_wrappers=1:nokey=1 "$OUT")"
else
  DUR="$(ffmpeg -hide_banner -i "$OUT" 2>&1 \
        | sed -n 's/.*Duration: \([0-9:.]*\).*/\1/p' | head -1)"
  DUR="$(python3 -c "
import sys
p=sys.argv[1].split(':'); print(float(p[0])*3600+float(p[1])*60+float(p[2]))
" "$DUR")"
fi

python3 - "$DUR" <<'PY'
import sys
d = float(sys.argv[1])
print(f"  duration: {d:.2f}s ({int(d//60):02d}:{d%60:05.2f})")
if d >= 180:
    print("ERROR: video reached the Devpost 3-minute limit.", file=sys.stderr)
    print("       Shorten the clip and re-run linux/record_video.sh.", file=sys.stderr)
    sys.exit(1)
print("  OK: under 3 minutes")
PY

echo
echo "Wrote $OUT"
echo "Next: upload it to YouTube as Public, update demo/VIDEO.md chapter marks."
