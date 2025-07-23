#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

PYTHON=${PYTHON:-python3}
export FFMPEG=${FFMPEG:-ffmpeg}
export NUMBA_CACHE_DIR=${NUMBA_CACHE_DIR:-"$PWD/.numba_cache"}
mkdir -p out data

render_video() {
  "$PYTHON" src/render.py out/kb_fractal_video.mp4
  "$FFMPEG" -nostdin -v error -y -i out/kb_fractal_video.mp4 -i out/alt_synth_audio.m4a \
    -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart \
    out/kb_fractal_final_synth_audio.mp4
}

case "${1:-all}" in
  all)
    "$PYTHON" src/audio.py
    render_video
    ;;
  audio)
    "$PYTHON" src/audio.py
    ;;
  render)
    if [ ! -f out/alt_synth_audio.m4a ]; then
      cp audio/alt_synth_audio.m4a out/alt_synth_audio.m4a
    fi
    render_video
    ;;
  
  *)
    printf '%s\n' "Usage: $0 [all|audio|render]" >&2
    exit 2
    ;;
esac
