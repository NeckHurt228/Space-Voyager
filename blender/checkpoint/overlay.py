"""caption + emoji layer. overlay.py frame.png out.png [t]   (t in seconds: pop-in timing; omitted = all on)"""
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"; CAP = "/usr/share/fonts/opentype/montserrat/Montserrat-ExtraBold.otf"
WORDS = [(0.0, "THE", "w"), (.28, "GUARD", "w"), (.72, "TAKES", "w"), (1.02, "ONE", "w"), (1.28, "LOOK", "w"), (1.72, "DENIED", "r")]
EMOJI = [(.35, "\U0001FAE1", .610, .352, .150), (1.72, "\U0001F6AB", .200, .245, .135)]
COL = {"w": (255, 255, 255), "r": (243, 88, 76), "b": (88, 208, 255)}
def pop(dt): return 0 if dt < 0 else (1 if dt > .2 else 1 - math.exp(-dt * 26) * math.cos(dt * 30))
def emoji(ch, w):
    f = ImageFont.truetype(EMO, 109); im = Image.new("RGBA", (160, 160)); ImageDraw.Draw(im).text((12, 12), ch, font=f, embedded_color=True); im = im.crop(im.getbbox()); return im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)
def put(base, layer, cx, cy, blur, dy):
    a = layer.getchannel("A"); sh = Image.new("RGBA", layer.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: int(v * .45))); pad = Image.new("RGBA", (layer.width + blur * 6, layer.height + blur * 6)); pad.paste(sh, (blur * 3, blur * 3 + dy)); pad = pad.filter(ImageFilter.GaussianBlur(blur)); pad.alpha_composite(layer, (blur * 3, blur * 3)); base.alpha_composite(pad, (max(0, round(cx - pad.width / 2)), max(0, round(cy - pad.height / 2))))
def compose(src, t=None):
    im = src.convert("RGBA"); W, H = im.size; u = W / 1080
    for t0, ch, x, y, s in EMOJI:
        k = 1 if t is None else pop(t - t0)
        if k > .05: put(im, emoji(ch, max(2, round(W * s * k))), x * W, y * H, round(7 * u), round(5 * u))
    cur = WORDS[-1] if t is None else [w for w in WORDS if w[0] <= t][-1]; k = 1 if t is None else .82 + .18 * pop(t - cur[0]); f = ImageFont.truetype(CAP, round(82 * u * k)); st = round(11 * u); b = f.getbbox(cur[1], stroke_width=st); l = Image.new("RGBA", (b[2] - b[0] + 4, b[3] - b[1] + 4)); d = ImageDraw.Draw(l); d.text((2 - b[0], 2 - b[1]), cur[1], font=f, fill=(0, 0, 0), stroke_width=st, stroke_fill=(12, 12, 14)); d.text((2 - b[0], 2 - b[1]), cur[1], font=f, fill=COL[cur[2]]); put(im, l, W / 2, .765 * H, round(5 * u), round(6 * u)); return im.convert("RGB")
if __name__ == "__main__": compose(Image.open(sys.argv[1]), float(sys.argv[3]) if len(sys.argv) > 3 else None).save(sys.argv[2])
