"""Generate the synthesized soundtrack in out/alt_synth_audio.m4a."""
import os, sys, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from render import ORDERS, TS, DUR, T_BURST, NFR, FPS, curve
FF = os.environ.get("FFMPEG", "ffmpeg")
SR = 48000
LEN = NFR / FPS


def write_m4a(x, path):
    x = np.clip(x, -1, 1)
    wav = path + '.wav'
    with wave.open(wav, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    subprocess.run([FF, '-nostdin', '-v', 'error', '-y', '-i', wav, '-c:a', 'aac', '-b:a', '192k', path], check=True)
    os.remove(wav)


def synth():
    n = int(LEN * SR) + SR
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(5)
    for k in ORDERS:
        P, u = curve(k)
        N = len(P) - 1
        d = np.diff(P, axis=0)
        turn = np.nonzero(np.abs(np.cross(d[:-1], d[1:])) > 1e-9)[0] + 1      # vertices where the curve turns
        ev = list(turn) if k < 7 else list(turn[::3])
        rate = len(ev) / DUR[k]
        amp = 0.33 / max(1.0, rate / 3.0) ** 0.5
        L = int((0.25 if rate < 20 else 0.06) * SR)
        tt = np.arange(L) / SR
        for v in [0] + ev:
            t = TS[k] + v / N * DUR[k]
            f = 330 * 2 ** (2.0 * u[v] + 0.15 * (k - 1))
            g = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * (18 if rate < 20 else 60))
            i = int(max(0, t) * SR)
            out[i:i + L] += amp * g[:max(0, min(L, n - i))]
        # pad at each new order
        i = int(max(0, TS[k]) * SR); Lp = int(1.2 * SR); tp = np.arange(Lp) / SR
        fp = 220 * 2 ** ((k - 1) / 6)
        out[i:i + Lp] += 0.12 * np.sin(2 * np.pi * fp * tp) * np.minimum(1, tp * 20) * np.exp(-tp * 2.5)
    # burst: noise whoosh + sparkles
    i = int(T_BURST * SR); Lb = int(2.6 * SR); tb = np.arange(Lb) / SR
    noise = rng.normal(0, 1, Lb)
    noise = np.convolve(noise, np.ones(6) / 6, 'same')
    out[i:i + Lb] += 0.35 * noise * np.exp(-tb * 1.6) * np.minimum(1, tb * 40)
    out[i:i + Lb] += 0.4 * np.sin(2 * np.pi * 55 * tb) * np.exp(-tb * 3)
    for _ in range(260):
        ts = rng.exponential(0.6); j = i + int(ts * SR)
        if j >= n - SR: continue
        ls = int(0.05 * SR); ttt = np.arange(ls) / SR; f = rng.uniform(1500, 4500)
        out[j:j + ls] += 0.06 * np.exp(-ts) * np.sin(2 * np.pi * f * ttt) * np.exp(-ttt * 70)
    out = out[:int(LEN * SR)]
    out = out / max(1e-6, np.abs(out).max()) * 0.85
    return np.stack([out, out], 1)


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
    write_m4a(synth(), os.path.join(ROOT, 'out', 'alt_synth_audio.m4a'))
    print('audio ok')
