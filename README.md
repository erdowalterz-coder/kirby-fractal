# Can KIRBY finish drawing this fractal? 🌀

[Download the finished video](video.mp4) · [Synth audio master](audio/alt_synth_audio.m4a)

## Build

Use Python 3.11 and an FFmpeg build with H.264 and AAC support.

```sh
python3.11 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
./build.sh
```

The build produces the finished render in `out/`. Use `./build.sh audio` or `./build.sh render` for one stage. Set `PYTHON` or `FFMPEG` to select the corresponding executable.

The renderer generates the fractal directly.
