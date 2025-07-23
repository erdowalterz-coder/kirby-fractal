"""out/review/sheet_kirby.png: Kirby crops from the final video (3x and 1x) plus a large clean drawing."""
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import render, skia
tl = render.Timeline()
frames = [0, 12, 45, 300, 600, 1000, 1300, 1440]
S = Image.new('RGB', (len(frames) * 310, 640), (30, 30, 30)); D = ImageDraw.Draw(S)
for i, F in enumerate(frames):
    t = F / 30
    if t < render.T_BURST:
        pos = tl.at(t)[2]
    else:
        tb = t - render.T_BURST; pos = np.array([render.X0 + render.L, render.Y0 + render.L + 0.5 * render.G_KIRBY * tb * tb])
    x, y = int(pos[0] * 2), int(pos[1] * 2)
    if F == 0: x, y = 360, 704
    raw = subprocess.run([render.FFMPEG, '-nostdin', '-v', 'error', '-i', 'out/kb_fractal_final_synth_audio.mp4', '-vf', f'select=eq(n\\,{F})', '-vframes', '1',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    im = Image.frombytes('RGB', (720, 1280), raw)
    c = im.crop((x - 50, y - 50, x + 50, y + 50))
    S.paste(c.resize((300, 300), Image.LANCZOS), (i * 310, 0)); S.paste(c, (i * 310 + 100, 320))
    D.text((i * 310 + 4, 304), f'frame {F}: 3x / 1x', fill=(255, 255, 0))
surf = skia.Surface(260, 260); cv = surf.getCanvas(); cv.clear(skia.Color(*render.BG))
render.draw_kirby(cv, 130, 125, 90)
big = Image.fromarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3])
S2 = Image.new('RGB', (S.width, 910), (30, 30, 30)); S2.paste(S, (0, 0)); S2.paste(big, (10, 645))
ImageDraw.Draw(S2).text((280, 650), 'Kirby character drawing and close-ups.', fill=(255, 255, 255))
S2.save('out/review/sheet_kirby.png')
