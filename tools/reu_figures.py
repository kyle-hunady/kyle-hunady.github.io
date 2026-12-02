"""Figures for reu.html (2021 NSF REU, Kwon lab, UC San Diego).

Data: the max-absorbance averages (3 wells each) printed by the 2021 Colab notebook (turbidity_1.ipynb,
cell 5). The plate-reader time series lived in a Google Sheet that was not archived, so only these
averages can be re-plotted. Same numbers as planning/personal/reu-ucsd-2021/reanalyze_turbidity.py.

Run: python tools/reu_figures.py <dir with poster_3000.png and mic_*.jpg>
"""
import sys, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "img"
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None

lam = np.array([550.0, 450.0, 350.0])
A = {"unmodified": [0.098433, 0.123867, 0.240333],
     "0:1 (tag only)": [0.358367, 0.522467, 1.014900],
     "1:1 DBCO": [0.293533, 0.426167, 0.844533],
     "5:1 DBCO": [0.539200, 0.811200, 1.461133]}
COL = {"unmodified": "#7f7f7f", "0:1 (tag only)": "#d62a8a", "1:1 DBCO": "#1f77b4", "5:1 DBCO": "#0b3d66"}
x = lam ** -3


def fit(xx, y):
    p = np.polyfit(xx, y, 1)
    r = y - np.polyval(p, xx)
    s2 = r @ r / (len(xx) - 2)
    X = np.c_[xx, np.ones_like(xx)]
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return p, se


res = {}
for k, y in A.items():
    y = np.array(y)
    (b, a), (sb, _) = fit(x, y)
    (_, ca), _ = fit(lam ** -2, 1 / (y * lam ** 3))
    res[k] = dict(slope=b, slope_se=sb, intercept=a, ch=ca)
ref = res["unmodified"]
ratio = {k: dict(before=r["intercept"] / ref["intercept"],
                 after=r["slope"] / ref["slope"],
                 after_se=r["slope"] / ref["slope"] * np.hypot(r["slope_se"] / r["slope"], ref["slope_se"] / ref["slope"]),
                 ch=ref["ch"] / r["ch"]) for k, r in res.items()}
for k, v in ratio.items():
    print(f"{k:16s} 2021 {v['before']:.2f}  slope {v['after']:.2f} ± {v['after_se']:.2f}  Carr-Hermans {v['ch']:.2f}")

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

# Figure 1: max absorbance vs lambda^-3, data as dots, fits as lines
fig, ax = plt.subplots(figsize=(7, 4.6))
xs = np.linspace(0, x.max() * 1.06, 60)
for k, y in A.items():
    r = res[k]
    ax.plot(xs * 1e9, r["intercept"] + r["slope"] * xs, "-", color=COL[k], lw=1.4, alpha=0.8)
    ax.plot([0], [r["intercept"]], "s", mfc="white", mec=COL[k], ms=7, mew=1.4, clip_on=False, zorder=4)
    ax.plot(x * 1e9, y, "o", color=COL[k], ms=7, zorder=5, label=k)
ax.set_xlim(0, x.max() * 1e9 * 1.06)
ax.set_ylim(0, 1.6)
ax.set_xlabel(r"$\lambda^{-3}$  ($10^{-9}$ nm$^{-3}$)")
ax.set_ylabel("maximum absorbance")
top = ax.secondary_xaxis("top", functions=(lambda v: v, lambda v: v))
top.set_xticks(x * 1e9, [f"{int(l)} nm" for l in lam])
top.spines["top"].set_visible(True)
ax.legend(frameon=False, loc="upper left", fontsize=10)
ax.annotate("open squares: the intercepts\nthe 2021 notebook compared", xy=(0.25, res["5:1 DBCO"]["intercept"]),
            xytext=(6.0, 1.30), fontsize=9, color="#555", va="center",
            arrowprops=dict(arrowstyle="-", color="#999", lw=0.8))
fig.tight_layout()
fig.savefig(OUT / "ucsd-turbidity-fit.png", dpi=200)
plt.close(fig)

# Figure 2: fiber mass/length relative to unmodified, three estimates per group
names = list(A)
fig, ax = plt.subplots(figsize=(7, 3.6))
yy = np.arange(len(names))[::-1]
for j, k in zip(yy, names):
    v = ratio[k]
    ax.plot(v["before"], j + 0.22, "o", mfc="white", mec="#888", ms=8, mew=1.4)
    ax.errorbar(v["after"], j, xerr=v["after_se"], fmt="o", color=COL[k], ms=9, capsize=3, lw=1.2)
    ax.plot(v["ch"], j - 0.22, "D", color=COL[k], mfc="white", ms=7, mew=1.4)
ax.axvline(1, color="#bbb", lw=0.8, zorder=0)
ax.set_yticks(yy, names)
ax.set_ylim(-0.6, len(names) - 0.4)
ax.set_xlim(0, 7.6)
ax.set_xlabel("fiber mass/length relative to unmodified")
h = [plt.Line2D([], [], ls="", marker="o", mfc="white", mec="#888", ms=8, mew=1.4),
     plt.Line2D([], [], ls="", marker="o", color="#333", ms=8),
     plt.Line2D([], [], ls="", marker="D", mfc="white", mec="#333", ms=7, mew=1.4)]
ax.legend(h, ["2021 (ratio of intercepts)", "corrected (ratio of slopes, ±1 SE)", "Carr–Hermans check"],
          frameon=False, fontsize=9, loc="upper right", bbox_to_anchor=(1.0, 1.04))
fig.tight_layout()
fig.savefig(OUT / "ucsd-mass-length.png", dpi=200)
plt.close(fig)

if SRC:
    # Poster, downsized for the web
    im = Image.open(SRC / "poster_3000.png").convert("RGB")
    im.resize((2000, 1200), Image.LANCZOS).save(OUT / "ucsd-poster.jpg", quality=86, optimize=True)
    # Home card thumbnail: the poster's center schematic alone (brain, injury, clot,
    # azide-carrying vehicles). The full center panel is mostly title text, which is
    # unreadable at card size, so crop to the mechanism.
    card = im.crop((830, 600, 2060, 1380)).convert("RGB")
    card.thumbnail((1100, 1100), Image.LANCZOS)
    card.save(OUT / "proj-reu.jpg", quality=86, optimize=True)
    # Three 10x microscope images in slide order (0:1, 1:1, 5:1)
    files = [SRC / "mic_531886_image3.jpg", SRC / "mic_932938_image6.jpg", SRC / "mic_4966526_image7.jpg"]
    labels = ["0:1", "1:1", "5:1"]
    s, gap = 640, 16
    panel = Image.new("RGB", (3 * s + 2 * gap, s), "white")
    try:
        font = ImageFont.truetype("arial.ttf", 44)
    except OSError:
        font = ImageFont.load_default()
    for i, (f, lab) in enumerate(zip(files, labels)):
        t = Image.open(f).convert("RGB").resize((s, s), Image.LANCZOS)
        d = ImageDraw.Draw(t)
        d.rectangle((0, 0, 110, 66), fill=(20, 20, 20))
        d.text((16, 8), lab, fill="white", font=font)
        panel.paste(t, (i * (s + gap), 0))
    panel.save(OUT / "ucsd-micrographs.jpg", quality=85, optimize=True)
