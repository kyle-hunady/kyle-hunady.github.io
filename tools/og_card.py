"""Build assets/img/og-card.png, the link-preview image (LinkedIn, Slack, iMessage).

    python -P tools/og_card.py <font_dir>   (-P: tools/copy.py shadows the stdlib)     # font_dir holds IBMPlexMono-{Regular,SemiBold}.ttf + PlexSans.ttf (variable)

1200 x 627 is LinkedIn's size (1.91:1), so nothing gets cropped. Every element sits inside a 72 px safe margin, the
headline is fitted to the column instead of running to the edge, and the colours are the site tokens in site.css
(--bg, --white, --muted, --accent). The photo is hero-disc.png re-cut to a hard circle with a thin gold ring,
because its soft dark edge read as a smudge against --bg.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

FD = os.path.join(sys.argv[1], "")
W, H, M = 1200, 627, 72
BG, WHITE, MUTED, ACCENT = (11, 12, 11), (242, 243, 240), (186, 188, 184), (217, 178, 111)
SS = 3                                                     # supersample, then downscale for clean edges


def mono(w, s):
    return ImageFont.truetype(FD + f"IBMPlexMono-{w}.ttf", s)


def sans(s, wght=400):
    f = ImageFont.truetype(FD + "PlexSans.ttf", s)
    try:
        f.set_variation_by_axes([wght, 100])   # axes are (Weight, Width)
    except Exception:
        pass
    return f


im = Image.new("RGB", (W * SS, H * SS), BG)
d = ImageDraw.Draw(im)

# photo: hard circle, thin gold ring
D = 330
px, py = M + 10, (H - D) // 2
src = Image.open("assets/img/hero-disc.png").convert("RGBA")
s = src.width
c = int(s * 0.06)                                          # trim the soft vignette rim
ph = src.crop((c, c, s - c, s - c)).resize((D * SS, D * SS), Image.LANCZOS)
mask = Image.new("L", ph.size, 0)
ImageDraw.Draw(mask).ellipse((0, 0, D * SS - 1, D * SS - 1), fill=255)
im.paste(ph.convert("RGB"), (px * SS, py * SS), mask)
r = 6 * SS
d.ellipse((px * SS - r, py * SS - r, (px + D) * SS + r, (py + D) * SS + r), outline=ACCENT, width=2 * SS)

# text column
x = px + D + 64
colw = W - M - x
lines = ["Materials science", "PhD candidate, Caltech"]
size = 60
while max(mono("SemiBold", size).getlength(l) for l in lines) > colw:
    size -= 1
head_f, name_f, sub_f = mono("SemiBold", size * SS), mono("Regular", 22 * SS), sans(28 * SS)
sub = ["Alloy thermodynamics and Mössbauer", "instruments for planetary surfaces"]
lh, sh = int(size * 1.2), 40
block = 22 + 28 + lh * 2 + 26 + sh * 2 + 26 + 3
y = (H - block) // 2
d.text((x * SS, y * SS), "KYLE HUNADY", font=name_f, fill=ACCENT)
y += 22 + 28
for l in lines:
    d.text((x * SS, y * SS), l, font=head_f, fill=WHITE)
    y += lh
y += 26
for l in sub:
    d.text((x * SS, y * SS), l, font=sub_f, fill=MUTED)
    y += sh
y += 26
d.rectangle((x * SS, y * SS, (x + 64) * SS, (y + 3) * SS), fill=ACCENT)

im = im.resize((W, H), Image.LANCZOS)
im.save("assets/img/og-card.png", optimize=True)
print("og-card.png", im.size, "headline", size, "px, column", colw, "px")
