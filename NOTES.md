# kb_fractal — "Can KIRBY finish drawing this fractal?"

visualisation: constant-speed tracing of Hilbert curves), so no physics sim.

## Ours
- src/render.py: same timeline / geometry / colours as measured (exact, shot for shot), skia 720x1280 at 2 px per
- Burst: analytic dots p0 + v0 t + g t^2/2, v0 = 0.85*(p0-centre) + N(0,38) + (0,-160), g 600; Kirby falls g 625.

## Synth audio

./build.sh audio writes out/alt_synth_audio.m4a. The synth export is out/kb_fractal_final_synth_audio.mp4.
