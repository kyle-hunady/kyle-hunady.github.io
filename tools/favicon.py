"""Favicon set from the latte log's cup icon (#i-cup in latte.html), in café gold.

Writes favicon-16/32/48.png, favicon.ico and apple-touch-icon.png at the repo root.
Run from anywhere: python tools/favicon.py. After a rebuild, bump ?v= on the icon links.
"""
import io
from pathlib import Path

import cairosvg
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
GOLD = "#D9B26F"  # --accent in assets/css/site.css

# Same paths as the #i-cup symbol; translate matches the .cafe-cup/.cup centring nudge in site.css.
SVG = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="{{s}}" height="{{s}}">
<g transform="translate(-0.5 0.5)" fill="none" stroke="{GOLD}" stroke-width="{{w}}" stroke-linecap="round" stroke-linejoin="round">
<path d="M4 9h13v5a6 6 0 0 1-6 6h-1a6 6 0 0 1-6-6z"/>
<path d="M17 11h1.5a2.5 2.5 0 0 1 0 5H17"/>
<path d="M8 3c0 1.5 1.5 1.5 1.5 3M12 3c0 1.5 1.5 1.5 1.5 3"/>
</g></svg>"""


def render(size: int, stroke: float = 1.7, pad: float = 0.0, bg: str | None = None) -> Image.Image:
    big = size * 8
    png = cairosvg.svg2png(bytestring=SVG.format(s=big, w=stroke).encode())
    im = Image.open(io.BytesIO(png)).convert("RGBA").resize((size, size), Image.LANCZOS)
    if pad or bg:
        canvas = Image.new("RGBA", (size, size), bg or (0, 0, 0, 0))
        inner = int(size * (1 - 2 * pad))
        canvas.alpha_composite(im.resize((inner, inner), Image.LANCZOS), ((size - inner) // 2,) * 2)
        im = canvas
    return im


# small sizes get a slightly heavier stroke so the outline survives at 16 px
sizes = {16: 2.2, 32: 1.9, 48: 1.7}
for s, w in sizes.items():
    render(s, w).save(ROOT / f"favicon-{s}.png")
render(256, 1.7).save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
render(180, 1.7, pad=0.08).save(ROOT / "apple-touch-icon.png")
print("wrote", ", ".join(f"favicon-{s}.png" for s in sizes), "favicon.ico apple-touch-icon.png")
