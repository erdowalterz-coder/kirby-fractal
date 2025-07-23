"""Kirby drawing (from kb_strings / kb_pi)."""
import math
import skia


def ellipse(canvas, cx, cy, rx, ry, paint):
    canvas.drawOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry), paint)


def draw_kirby(canvas, x, y, r, ang=0.0):
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(math.degrees(ang))
    aa = dict(AntiAlias=True)
    outline = skia.Paint(Color=skia.Color(150, 40, 85), Style=skia.Paint.kStroke_Style, StrokeWidth=max(1.2, 0.09 * r), **aa)
    # soft glow so Kirby reads on the dark background
    glow = skia.Paint(Color=skia.Color(255, 150, 200, 90), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.35 * r), **aa)
    canvas.drawCircle(0, 0, 1.15 * r, glow)
    # feet (behind the body)
    foot = skia.Paint(Color=skia.Color(214, 22, 78), **aa)
    for s in (-1, 1):
        canvas.save()
        canvas.translate(s * 0.48 * r, 0.8 * r)
        canvas.rotate(s * -22)
        ellipse(canvas, 0, 0, 0.42 * r, 0.27 * r, foot)
        ellipse(canvas, 0, 0, 0.42 * r, 0.27 * r, outline)
        canvas.restore()
    # stubby arms
    arm = skia.Paint(Color=skia.Color(250, 160, 196), **aa)
    for s in (-1, 1):
        canvas.save()
        canvas.translate(s * 0.93 * r, 0.12 * r)
        canvas.rotate(s * 25)
        ellipse(canvas, 0, 0, 0.26 * r, 0.2 * r, arm)
        ellipse(canvas, 0, 0, 0.26 * r, 0.2 * r, outline)
        canvas.restore()
    # body
    body = skia.Paint(AntiAlias=True)
    body.setShader(skia.GradientShader.MakeRadial(
        (-0.35 * r, -0.4 * r), 1.5 * r,
        [skia.Color(255, 205, 225), skia.Color(250, 160, 196), skia.Color(236, 120, 168)], [0.0, 0.55, 1.0]))
    canvas.drawCircle(0, 0, r, body)
    canvas.drawCircle(0, 0, r, outline)
    # blush
    blush = skia.Paint(Color=skia.Color(255, 70, 120, 200), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.04 * r + 0.3), **aa)
    for s in (-1, 1):
        ellipse(canvas, s * 0.55 * r, 0.2 * r, 0.2 * r, 0.1 * r, blush)
    # eyes: tall black ovals, blue lower part, white highlight
    for s in (-1, 1):
        ex, ey, rx, ry = s * 0.21 * r, -0.17 * r, 0.13 * r, 0.33 * r
        rect = skia.Rect.MakeLTRB(ex - rx, ey - ry, ex + rx, ey + ry)
        canvas.save()
        clip = skia.Path(); clip.addOval(rect)
        canvas.clipPath(clip, skia.ClipOp.kIntersect, True)
        canvas.drawOval(rect, skia.Paint(Color=skia.Color(15, 10, 25), **aa))
        ellipse(canvas, ex, ey + 0.62 * ry, 0.95 * rx, 0.55 * ry, skia.Paint(Color=skia.Color(40, 90, 230), **aa))
        canvas.restore()
        ellipse(canvas, ex, ey - 0.45 * ry, 0.62 * rx, 0.36 * ry, skia.Paint(Color=skia.Color(255, 255, 255), **aa))
    # small smile
    mouth = skia.Paint(Color=skia.Color(150, 20, 60), Style=skia.Paint.kStroke_Style, StrokeWidth=max(1.0, 0.06 * r),
                       StrokeCap=skia.Paint.kRound_Cap, **aa)
    canvas.drawArc(skia.Rect.MakeLTRB(-0.12 * r, 0.12 * r, 0.12 * r, 0.3 * r), 20, 140, False, mouth)
    canvas.restore()


