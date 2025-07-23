'Kirby project.'
import sys, os, math, subprocess, colorsys
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from hilbert import hilbert
from kirby import draw_kirby

FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
W, H, FPS, PX = 720, 1280, 30, 2.0
NFR = 1513
BG = (2, 4, 27)
FONT = os.path.join(ROOT, 'assets', 'LiberationSans-Bold.ttf')

# ---- geometry / timeline (measured, NOTES.md) ----
X0, Y0, L = 39.5, 166.2, 280.0
ORDERS = list(range(1, 8))
T_START0 = -0.017
DUR = {k: 3.2 + 1.2 * (k - 1) for k in ORDERS}          # 3.2, 4.4, ... 10.4 s, constant speed per order
TS = {}
_t = T_START0
for k in ORDERS:
    TS[k] = _t; _t += DUR[k]
T_END = _t                                                # 47.583
T_BURST = 47.57
KR = 10.0
G_DOT, G_KIRBY = 600.0, 625.0
TITLE = ('KIRBY SAYS POYO', 'FOR EACH ANGLE')
TITLE_FADE = (4.17, 4.9)
ZOOM0, ZOOM_T = 3.6, 0.6                                  # K2


def curve(k):
    """points in drawing order (even orders are drawn from the bottom-right end) and per-point hue fraction u
    (u = 0 at the bottom-left start of the unreversed curve -> red, 1 -> magenta)."""
    P = hilbert(k) * L + np.array([X0, Y0])
    u = np.linspace(0, 1, len(P))
    if k % 2 == 0:
        P, u = P[::-1].copy(), u[::-1].copy()
    return P, u


def hue_col(u, s=0.85, v=1.0, a=1.0):
    r, g, b = colorsys.hsv_to_rgb(((10 + 330 * u) % 360) / 360, s, v)
    return skia.Color4f(r, g, b, a)


def line_w(k):
    sp = L / (2 ** k - 1)
    return min(4.0, 0.5 * sp)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


class Timeline:
    """state at time t: current order, drawn parameter s (segments), Kirby position."""
    def __init__(self):
        self.C = {k: curve(k) for k in ORDERS}

    def at(self, t):
        if t >= T_END:
            k = 7
        else:
            k = max(o for o in ORDERS if TS[o] <= t) if t >= TS[1] else 1
        P, _ = self.C[k]
        N = len(P) - 1
        s = min(N, max(0.0, (t - TS[k]) / DUR[k] * N))
        i = min(int(s), N - 1)
        f = s - i
        pos = P[i] * (1 - f) + P[i + 1] * f
        return k, s, pos


class Renderer:
    def __init__(self):
        self.tl = Timeline()
        self.surface = skia.Surface(W, H)
        tf = skia.Typeface.MakeFromFile(FONT)
        self.f_title = skia.Font(tf, 41)
        self.f_count = skia.Font(tf, 30)
        for f in (self.f_title, self.f_count):
            f.setEdging(skia.Font.Edging.kAntiAlias)
        # chunked paths per order (constant colour per chunk)
        self.chunks = {}
        for k in ORDERS:
            P, u = self.tl.C[k]
            N = len(P) - 1
            cs = max(1, N // 256) if k >= 5 else 1
            lst = []
            for a in range(0, N, cs):
                b = min(N, a + cs)
                path = skia.Path()
                path.moveTo(*(P[a] * PX))
                for j in range(a + 1, b + 1):
                    path.lineTo(*(P[j] * PX))
                lst.append((a, b, path, float(u[a:b + 1].mean())))
            self.chunks[k] = lst
        # roll angle per frame (distance / radius, capped per frame so the face stays readable at high speed)
        self.ang = np.zeros(NFR)
        prev = self.tl.at(0)[2]
        a = 0.0; rate = 0.0
        for F in range(1, NFR):
            t = F / FPS
            if t < T_BURST:
                pos = self.tl.at(t)[2]
                d = float(np.hypot(*(pos - prev))); prev = pos
                rate = min(d / KR, 0.45)
            else:
                rate *= 0.97
            a += rate
            self.ang[F] = a
        # burst dots (one per vertex of the order-7 curve)
        P7, u7 = self.tl.C[7]
        rng = np.random.default_rng(11)
        c = np.array([X0 + L / 2, Y0 + L / 2])
        self.d_p0 = P7.copy()
        self.d_v0 = (P7 - c) * 0.85 + rng.normal(0, 38, P7.shape) + np.array([0.0, -160.0])
        self.d_u = u7
        self.d_r = rng.uniform(1.2, 1.9, len(P7))
        self.d_cols = [hue_col(x, 0.85, 1.0).toColor() for x in np.linspace(0, 1, 128)]

    # ------------------------------------------------------------------
    def stroke(self, w, col4f):
        return skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w * PX, Color4f=col4f,
                          StrokeJoin=skia.Paint.kMiter_Join, StrokeCap=skia.Paint.kSquare_Cap)

    def draw_order(self, canvas, k, s, dim):
        P, u = self.tl.C[k]
        w = line_w(k)
        full = [ch for ch in self.chunks[k] if ch[1] <= s]
        part = None
        n_full = int(s)
        last_b = full[-1][1] if full else 0
        if s > last_b + 1e-9:
            path = skia.Path(); path.moveTo(*(P[last_b] * PX))
            for j in range(last_b + 1, n_full + 1):
                path.lineTo(*(P[j] * PX))
            i = min(n_full, len(P) - 2); f = s - i
            q = P[i] * (1 - f) + P[i + 1] * f
            path.lineTo(*(q * PX))
            part = (last_b, s, path, float(u[last_b:n_full + 2].mean()))
        items = full + ([part] if part else [])
        a = 0.2 if dim is True else (1.0 if dim is False else float(dim))   # dim: True / False / alpha
        if a < 0.999:
            for (_, _, path, uu) in items:
                canvas.drawPath(path, self.stroke(w, hue_col(uu, 0.85, 1.0, a)))
            return
        op = self.stroke(w + 1.0, skia.Color4f(3 / 255, 2 / 255, 7 / 255, 1))
        for it in items:
            canvas.drawPath(it[2], op)
        for (_, _, path, uu) in items:
            canvas.drawPath(path, self.stroke(w, hue_col(uu)))

    def text_c(self, canvas, txt, cx, y, font, a=1.0):
        w = font.measureText(txt)
        canvas.drawString(txt, cx - w / 2, y, font, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, 1, 1, a)))

    def frame(self, F):
        t = F / FPS
        canvas = self.surface.getCanvas()
        canvas.clear(skia.Color(*BG))
        k, s, pos = self.tl.at(min(t, T_END - 1e-6))

        canvas.save()
        e = ease(t / ZOOM_T)
        if e < 1.0:
            z = ZOOM0 + (1.0 - ZOOM0) * e
            K1 = pos * PX
            A = np.array([W / 2, H * 0.55]) * (1 - e) + K1 * e
            canvas.translate(*A); canvas.scale(z, z); canvas.translate(*(-K1))
        if t < T_BURST:
            if k > 1:
                self.draw_order(canvas, k - 1, len(self.tl.C[k - 1][0]) - 1,
                                0.2 + 0.8 * (1 - min(1.0, (t - TS[k]) / 0.75)) ** 2)   # measured fade to dim
            self.draw_order(canvas, k, s, False)
            draw_kirby(canvas, pos[0] * PX, pos[1] * PX, KR * PX, self.ang[F])
        else:
            tb = t - T_BURST
            p = self.d_p0 + self.d_v0 * tb + np.array([0.0, 0.5 * G_DOT * tb * tb])
            vis = (p[:, 1] < 650) & (p[:, 0] > -10) & (p[:, 0] < 370)
            if vis.any():
                dark = skia.Paint(AntiAlias=True, Color=skia.Color(3, 2, 7))
                idx = np.nonzero(vis)[0]
                for i in idx:
                    canvas.drawCircle(p[i, 0] * PX, p[i, 1] * PX, (self.d_r[i] + 0.55) * PX, dark)
                cp = skia.Paint(AntiAlias=True)
                for i in idx:
                    cp.setColor(self.d_cols[min(127, int(self.d_u[i] * 127.999))])
                    canvas.drawCircle(p[i, 0] * PX, p[i, 1] * PX, self.d_r[i] * PX, cp)
            kp = np.array([X0 + L, Y0 + L]) + np.array([0.0, 0.5 * G_KIRBY * tb * tb])
            if kp[1] < 660:
                draw_kirby(canvas, kp[0] * PX, kp[1] * PX, KR * PX, self.ang[F])
        canvas.restore()
        # screen-space text
        a0, a1 = TITLE_FADE
        ta = 1.0 if t < a0 else max(0.0, 1.0 - (t - a0) / (a1 - a0))
        if ta > 0:
            self.text_c(canvas, TITLE[0], W / 2, 96.5 * PX, self.f_title, ta)
            self.text_c(canvas, TITLE[1], W / 2, 121.5 * PX, self.f_title, ta)
        # goal counter (K3): fractal level reached, from frame 0 until the burst
        if t < T_BURST + 0.6:
            ca = 1.0 if t < T_BURST else max(0.0, 1 - (t - T_BURST) / 0.6)
            done = t >= T_END - 0.02
            txt = f"LEVEL {k} / 7"
            self.text_c(canvas, txt, W / 2, 505 * PX, self.f_count, 0.85 * ca)
        return self.surface.makeImageSnapshot()


def main():
    args = sys.argv[1:]
    out = args[0]
    R = Renderer()
    if '--png' in args:
        d = args[args.index('--png') + 1]
        os.makedirs(d, exist_ok=True)
        for F in [int(x) for x in args[args.index('--list') + 1].split(',')]:
            R.frame(F).save(os.path.join(d, f'k{F:04d}.png'), skia.kPNG)
        return
    a, b = 0, NFR
    if '--frames' in args:
        s = args[args.index('--frames') + 1].split(':')
        a, b = int(s[0]), int(s[1])
    cmd = [FFMPEG, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
           '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for F in range(a, b):
        arr = R.frame(F).toarray(colorType=skia.kRGBA_8888_ColorType)
        p.stdin.write(arr.tobytes())
        if F % 120 == 0:
            print('frame', F, flush=True)
    p.stdin.close()
    p.wait()


if __name__ == '__main__':
    main()
