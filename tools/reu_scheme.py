"""Two schematics for reu.html (2021 NSF REU, Kwon lab, UC San Diego).

Writes assets/img/ucsd-two-step.svg and assets/img/ucsd-spaac.svg.

Both are SCHEMATICS, not data: lines and labels, no measured points. The REU's measured
numbers live in ucsd-turbidity-fit.png and ucsd-mass-length.png (tools/reu_figures.py).

Structures are drawn from connectivity, not from memory:
  DBCO (dibenzocyclooctyne-amine), PubChem CID 77078258,
  SMILES C1C2=CC=CC=C2C#CC3=CC=CC=C3N1C(=O)CCN
    -> 8-membered ring = CH2, 2 C of benzo A, C#C, 2 C of benzo B, N; the N carries the acyl
       linker that joins it to a lysine side chain on fibrinogen.
  Product = 1,2,3-triazole fused across the two former alkyne carbons, N1 bearing the azide's R.

Dosing numbers in the first figure are the published mouse regimen (Kandell 2024,
doi:10.1002/adma.202301738): SCO-fibrinogen IV 3 h after injury, azide material 6 or 24 h later.

Run: python -I tools/reu_scheme.py      (-I because tools/copy.py shadows stdlib copy)
"""
import math
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "img"

INK = "#1E211D"
MUTED = "#4A4F48"
FAINT = "#8C918A"
PAPER = "#F7F7F4"
BLOOD = "#EDEAE4"
GOLD = "#8A6A3E"
BLUE = "#0B3D66"
PINK = "#C4287E"
SANS = "Helvetica Neue, Helvetica, Arial, sans-serif"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def txt(x, y, s, size=15, fill=INK, anchor="start", weight="400", style="normal", ls="0"):
    return ('<text x="%.1f" y="%.1f" font-family="%s" font-size="%s" fill="%s" '
            'text-anchor="%s" font-weight="%s" font-style="%s" letter-spacing="%s">%s</text>'
            % (x, y, SANS, size, fill, anchor, weight, style, ls, esc(s)))


def line(x1, y1, x2, y2, stroke=INK, w=1.6, cap="round", dash=None, op=1.0):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%s" '
            'stroke-linecap="%s" opacity="%s"%s/>' % (x1, y1, x2, y2, stroke, w, cap, op, d))


def circle(cx, cy, r, fill="none", stroke=INK, w=1.6, op=1.0):
    return ('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s" stroke="%s" stroke-width="%s" '
            'opacity="%s"/>' % (cx, cy, r, fill, stroke, w, op))


def path(d, fill="none", stroke=INK, w=1.6, cap="round", join="round", op=1.0, dash=None):
    da = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<path d="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linecap="%s" '
            'stroke-linejoin="%s" opacity="%s"%s/>' % (d, fill, stroke, w, cap, join, op, da))


def schematic_tag(x, y):
    return txt(x, y, "SCHEMATIC", size=10, fill=FAINT, weight="600", ls="1.4")


def arrow_defs():
    return ('<defs>'
            '<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
            'markerHeight="7" orient="auto-start-reverse">'
            '<path d="M 0 0 L 10 5 L 0 10 z" fill="%s"/></marker>'
            '<marker id="ahm" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" '
            'markerHeight="6" orient="auto-start-reverse">'
            '<path d="M 0 0 L 10 5 L 0 10 z" fill="%s"/></marker>'
            '</defs>' % (INK, MUTED))


# ----------------------------------------------------------------------------- figure 1
def fibrinogen(cx, cy, scale=1.0, sco=True, angle=0.0):
    """Trinodular fibrinogen: three domains in a row. A filled wedge marks a bound cyclooctyne."""
    out = []
    a = math.radians(angle)
    dx, dy = math.cos(a), math.sin(a)
    d = 7.5 * scale
    r_mid, r_end = 4.2 * scale, 3.4 * scale
    pts = [(cx - d * dx, cy - d * dy), (cx, cy), (cx + d * dx, cy + d * dy)]
    out.append(line(pts[0][0], pts[0][1], pts[2][0], pts[2][1], stroke=MUTED, w=1.3))
    for (px, py), r in zip(pts, (r_end, r_mid, r_end)):
        out.append(circle(px, py, r, fill=PAPER, stroke=MUTED, w=1.3))
    if sco:
        nx, ny = -dy, dx
        bx, by = cx + nx * 5.0 * scale, cy + ny * 5.0 * scale
        out.append(line(cx, cy, bx, by, stroke=GOLD, w=1.5))
        out.append(circle(bx, by, 3.0 * scale, fill=GOLD, stroke=GOLD, w=1.2))
    return "".join(out)


def cargo(cx, cy, r=7.0, reacted=False):
    col = PINK
    out = [circle(cx, cy, r, fill=(col if reacted else PAPER), stroke=col, w=1.8)]
    out.append(txt(cx, cy + 3.6, "N₃", size=10, fill=(PAPER if reacted else col),
                   anchor="middle", weight="700"))
    return "".join(out)


def panel(x0, w, idx, title, when, body):
    out = [txt(x0, 34, "%d." % idx, size=15, fill=GOLD, weight="700"),
           txt(x0 + 20, 34, title, size=15, fill=INK, weight="700"),
           txt(x0, 56, when, size=12.5, fill=MUTED)]
    out.append(line(x0, 68, x0 + w, 68, stroke=FAINT, w=1.0, op=0.5))
    out.append(body)
    return "".join(out)


def vessel(x0, w, ytop=118, ybot=252, tear=None):
    """Lumen band with walls. tear=(xa,xb) opens the lower wall."""
    out = ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>'
           % (x0, ytop, w, ybot - ytop, BLOOD)]
    out.append(line(x0, ytop, x0 + w, ytop, stroke=MUTED, w=2.2, cap="butt"))
    if tear is None:
        out.append(line(x0, ybot, x0 + w, ybot, stroke=MUTED, w=2.2, cap="butt"))
    else:
        xa, xb = tear
        out.append(line(x0, ybot, xa, ybot, stroke=MUTED, w=2.2, cap="butt"))
        out.append(line(xb, ybot, x0 + w, ybot, stroke=MUTED, w=2.2, cap="butt"))
    out.append(txt(x0 + 4, ytop - 9, "blood vessel", size=11, fill=FAINT))
    out.append(txt(x0 + 4, ybot + 60, "brain tissue", size=11, fill=FAINT))
    return "".join(out)


def clot(cx, ywall, rx=74, ry=50, cid="c0", seed=0, sco=0, reacted=0):
    """Fibrin plug straddling the tear: crossing strands clipped to a dome, DBCO on the top face.

    The dome bulges into the lumen and extends below the wall, which is the point -- the mesh is
    perivascular and still reachable from the blood.
    """
    rng = [((i * 61 + seed * 157 + 13) % 101) / 101.0 for i in range(120)]
    out = ['<clipPath id="%s"><ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f"/></clipPath>'
           % (cid, cx, ywall, rx, ry)]
    out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="0.55"/>'
               % (cx, ywall, rx, ry, "#DCE6EE"))
    strands = ['<g clip-path="url(#%s)">' % cid]
    k = 0
    for i in range(16):
        a0 = 2 * math.pi * rng[k % 120]
        k += 1
        a1 = a0 + math.pi * (0.55 + 0.9 * rng[k % 120])
        k += 1
        p0 = (cx + rx * 1.12 * math.cos(a0), ywall + ry * 1.12 * math.sin(a0))
        p1 = (cx + rx * 1.12 * math.cos(a1), ywall + ry * 1.12 * math.sin(a1))
        mx = cx + (rx * 0.75) * (rng[k % 120] - 0.5) * 2
        k += 1
        my = ywall + (ry * 0.75) * (rng[k % 120] - 0.5) * 2
        k += 1
        strands.append(path("M %.1f %.1f Q %.1f %.1f %.1f %.1f"
                            % (p0[0], p0[1], mx, my, p1[0], p1[1]),
                            stroke=BLUE, w=1.5, op=0.6))
    strands.append("</g>")
    out.append("".join(strands))
    out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="none" stroke="%s" '
               'stroke-width="1.2" opacity="0.45"/>' % (cx, ywall, rx, ry, BLUE))
    # DBCO on the face that meets the blood: evenly along the upper arc, stems pointing outward
    for i in range(sco):
        t = -0.88 * math.pi + 0.76 * math.pi * (i + 0.5) / max(sco, 1)
        px, py = cx + rx * 0.9 * math.cos(t), ywall + ry * 0.9 * math.sin(t)
        nxv, nyv = math.cos(t), math.sin(t) * 0.9
        nl = math.hypot(nxv, nyv) or 1.0
        ex, ey = px + nxv / nl * 15, py + nyv / nl * 15
        filled = i < reacted
        col = PINK if filled else GOLD
        out.append(line(px, py, ex, ey, stroke=col, w=1.6))
        out.append(circle(ex + nxv / nl * 3.4, ey + nyv / nl * 3.4, 3.6,
                          fill=(col if filled else PAPER), stroke=col, w=1.4))
    return "".join(out)


def build_two_step(suffix="", stacked=False):
    """Three panels side by side, or stacked for a phone-width <picture> source."""
    pw, gap = 412, 47
    PH = 480                       # one panel's height, including its prose block
    YW = 258                       # the vessel's lower wall, where the clot straddles
    if stacked:
        W, H = pw + 132, 3 * PH - 18
        places = [(28, 0), (28, PH - 9), (28, 2 * (PH - 9))]
    else:
        W, H = 1400, PH
        places = [(32, 0), (32 + pw + gap, 0), (32 + 2 * (pw + gap), 0)]
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
         'role="img">' % (W, H, W, H), arrow_defs(),
         '<rect width="%d" height="%d" fill="%s"/>' % (W, H, PAPER)]
    panels = []

    def prose(x0, lines):
        out = [txt(x0, 372, lines[0], size=13, fill=INK)]
        for i, t in enumerate(lines[1:]):
            out.append(txt(x0, 394 + 20 * i, t, size=13, fill=MUTED))
        return "".join(out)

    # panel 1 -- modified fibrinogen circulates and is consumed into the clot at the tear
    x0 = 0
    cx = x0 + pw / 2
    b = [vessel(x0, pw, ybot=YW, tear=(cx - 70, cx + 70))]
    b.append(clot(cx, YW, cid="clotA" + suffix, seed=1, sco=3))
    for fx, fy, ang in [(x0 + 44, 146, 12), (x0 + 126, 182, -18), (x0 + 206, 142, 8),
                        (x0 + 300, 178, 20), (x0 + 366, 148, -10)]:
        b.append(fibrinogen(fx, fy, scale=1.6, angle=ang))
    b.append('<line x1="%.1f" y1="106" x2="%.1f" y2="106" stroke="%s" stroke-width="1.3" '
             'marker-end="url(#ahm)"/>' % (x0 + 104, x0 + 186, MUTED))
    b.append(txt(x0 + 194, 110, "blood flow", size=11, fill=FAINT))
    b.append(line(cx + 46, YW - 26, cx + 112, 196, stroke=GOLD, w=1.2))
    b.append(txt(cx + 116, 192, "DBCO-fibrinogen", size=11.5, fill=GOLD))
    b.append(txt(cx + 116, 207, "built into the fibrin", size=11.5, fill=GOLD))
    b.append(prose(x0, ["DBCO-fibrinogen is injected into the blood.",
                        "Thrombin converts it to fibrin only where a vessel has",
                        "torn, so the cyclooctyne ends up in the clot and",
                        "nowhere else."]))
    panels.append(panel(x0, pw, 1, "Build the clot", "3 h after the impact, barrier still open",
                   "".join(b)))

    # panel 2 -- the scaffold, cyclooctyne facing the lumen
    x0 = 0
    cx = x0 + pw / 2
    b = [vessel(x0, pw, ybot=YW, tear=(cx - 70, cx + 70))]
    b.append(clot(cx, YW, cid="clotB" + suffix, seed=2, sco=6))
    b.append(path("M %.1f 104 Q %.1f 88 %.1f 104" % (x0 + 128, cx + 36, x0 + pw - 60),
                  stroke=FAINT, w=1.3, dash="5 5"))
    b.append(txt(cx + 36, 84, "barrier reseals", size=11.5, fill=FAINT, anchor="middle"))
    b.append(line(cx + 52, YW - 40, cx + 120, 180, stroke=GOLD, w=1.2))
    b.append(txt(cx + 124, 176, "DBCO facing the lumen", size=11.5, fill=GOLD))
    b.append(prose(x0, ["The fibrin plugs the tear and sits against the vessel",
                        "wall, so it stays reachable from the blood after the",
                        "barrier closes. In mice it is still there four days",
                        "later."]))
    panels.append(panel(x0, pw, 2, "Wait", "the drug window has shut", "".join(b)))

    # panel 3 -- azide cargo captured on contact
    x0 = 0
    cx = x0 + pw / 2
    b = [vessel(x0, pw, ybot=YW, tear=(cx - 70, cx + 70))]
    b.append(clot(cx, YW, cid="clotC" + suffix, seed=2, sco=6, reacted=3))
    for fx, fy in [(x0 + 40, 152), (x0 + 92, 190), (x0 + 148, 146), (x0 + 318, 166),
                   (x0 + 372, 196)]:
        b.append(cargo(fx, fy, r=8.5))
    b.append('<line x1="%.1f" y1="106" x2="%.1f" y2="106" stroke="%s" stroke-width="1.3" '
             'marker-end="url(#ahm)"/>' % (x0 + 104, x0 + 186, MUTED))
    b.append(txt(x0 + 194, 110, "most of the dose flows past and clears", size=11, fill=FAINT))
    b.append(line(cx - 44, YW - 42, cx - 96, 152, stroke=PINK, w=1.2))
    b.append(txt(cx - 100, 148, "captured", size=11.5, fill=PINK, anchor="end"))
    b.append(prose(x0, ["An azide-tagged cargo is injected and circulates.",
                        "Nothing pulls it in. What happens to pass the clot",
                        "reacts with a DBCO and is held there covalently."]))
    panels.append(panel(x0, pw, 3, "Click the cargo on", "6 to 24 h after the fibrinogen",
                   "".join(b)))

    for body, (px, py) in zip(panels, places):
        s.append('<g transform="translate(%.1f,%.1f)">%s</g>' % (px, py, body))
    s.append(schematic_tag(W - 40 - 74, H - 14))
    s.append("</svg>")
    name = "ucsd-two-step-tall.svg" if stacked else "ucsd-two-step.svg"
    (OUT / name).write_text("".join(s), encoding="utf-8")


# ----------------------------------------------------------------------------- figure 2
# Structures come from RDKit, so the geometry, the ring fusion and the regiochemistry are not
# drawn by hand. Needs the rdkit-env conda environment (built from the defaults channel):
#   C:/Users/kyleh/miniconda3/envs/rdkit-env/python.exe tools/reu_scheme.py
# The committed SVG is the artifact; nobody needs rdkit to serve the site.
DBCO_SMI = "C1C2=CC=CC=C2C#CC3=CC=CC=C3N1C(=O)CC[*:1]"      # PubChem CID 77078258 skeleton
AZIDE_SMI = "[*:2]N=[N+]=[N-]"
# SPAAC gives two regioisomers; this is one of them, confirmed by running the reaction in RDKit
# (ReactionFromSmarts "[C:1]#[C:2].[NX2:3]=[N+:4]=[N-:5]>>[C:1]1=[C:2][N+0:5]=[N+0:4][N+0:3]1").
PROD_SMI = "C1C2=CC=CC=C2C3=C(C4=CC=CC=C4N1C(=O)CC[*:1])N(N=N3)[*:2]"

BOND_LEN = 30


def _render(smi, w, h, labels, bond=None):
    """RDKit depiction -> (inner svg, {atom tag: (x, y)}) in the drawing's own coordinates."""
    from rdkit import Chem
    from rdkit.Chem import AllChem
    from rdkit.Chem.Draw import rdMolDraw2D

    m = Chem.MolFromSmiles(smi)
    if m is None:
        raise SystemExit("could not parse " + smi)
    for a in m.GetAtoms():
        if a.GetAtomicNum() == 0 and a.GetAtomMapNum() in labels:
            a.SetProp("atomLabel", labels[a.GetAtomMapNum()])
    AllChem.Compute2DCoords(m)
    d = rdMolDraw2D.MolDraw2DSVG(w, h)
    o = d.drawOptions()
    o.clearBackground = False
    o.fixedBondLength = bond or BOND_LEN
    o.bondLineWidth = 2
    o.additionalAtomLabelPadding = 0.14
    o.setBackgroundColour((0, 0, 0, 0))
    rdMolDraw2D.PrepareAndDrawMolecule(d, m)
    d.FinishDrawing()
    svg = d.GetDrawingText()
    inner = svg.split("<!-- END OF HEADER -->", 1)[1].rsplit("</svg>", 1)[0]
    coords = {}
    for a in m.GetAtoms():
        p = d.GetDrawCoords(a.GetIdx())
        coords[a.GetIdx()] = (p.x, p.y)
    alkyne = [b for b in m.GetBonds() if str(b.GetBondType()) == "TRIPLE"]
    if alkyne:
        coords["alkyne"] = tuple(
            (coords[alkyne[0].GetBeginAtomIdx()][k] + coords[alkyne[0].GetEndAtomIdx()][k]) / 2
            for k in (0, 1))
    tri = m.GetSubstructMatch(Chem.MolFromSmarts("c1nnnc1") or Chem.MolFromSmarts("C1=CN=NN1"))
    if not tri:
        tri = m.GetSubstructMatch(Chem.MolFromSmarts("C1=CN=NN1"))
    if tri:
        coords["triazole"] = (sum(coords[i][0] for i in tri) / len(tri),
                              sum(coords[i][1] for i in tri) / len(tri))
    return inner, coords


def place(inner, x, y):
    return '<g transform="translate(%.1f,%.1f)">%s</g>' % (x, y, inner)


def build_spaac(tall=False):
    """Reactants then product across, or stacked for a phone-width <picture> source."""
    if tall:
        W, H = 640, 1210
        slots = [(80, 96, 480, 290), (100, 498, 440, 170), (80, 812, 480, 300)]
        bond = 26
    else:
        W, H = 1400, 500
        slots = [(30, 96, 400, 300), (490, 96, 250, 300), (900, 96, 460, 300)]
        bond = BOND_LEN
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
         'role="img">' % (W, H, W, H), arrow_defs(),
         '<rect width="%d" height="%d" fill="%s"/>' % (W, H, PAPER)]

    s.append(txt(32, 44, "The click reaction", size=16, fill=INK, weight="700"))
    s.append(txt(32, 66, "strain-promoted azide\u2013alkyne cycloaddition (SPAAC)", size=13,
                 fill=MUTED))
    s.append(line(32, 82, W - 32, 82, stroke=FAINT, w=1.0, op=0.5))

    specs = [(DBCO_SMI, {1: "fibrinogen"}, "DBCO",
              "a cyclooctyne, tied to fibrinogen through a lysine side chain"),
             (AZIDE_SMI, {2: "cargo"}, "organic azide",
              "carried by the dye, the PEG or the enzyme"),
             (PROD_SMI, {1: "fibrinogen", 2: "cargo"}, "1,2,3-triazole",
              "covalent, and it does not come apart")]
    cos = []
    for (smi, labels, name, sub), (sx, sy, sw, sh) in zip(specs, slots):
        inner, co = _render(smi, sw, sh, labels, bond=bond)
        s.append(place(inner, sx, sy))
        cos.append((co, sx, sy, sw, sh))
        s.append(txt(sx + sw / 2, sy + sh + 30, name, size=14.5, fill=INK, anchor="middle",
                     weight="700"))
        s.append(txt(sx + sw / 2, sy + sh + 52, sub, size=12, fill=MUTED, anchor="middle"))

    # ring strain, pointed at the alkyne RDKit actually drew
    co, sx, sy, sw, sh = cos[0]
    if "alkyne" in co:
        px, py = sx + co["alkyne"][0], sy + co["alkyne"][1]
        s.append(line(px + 6, py - 6, px + 48, py - 40, stroke=GOLD, w=1.2))
        s.append(txt(px + 52, py - 44, "the strained triple bond", size=12, fill=GOLD))
        s.append(txt(px + 52, py - 28, "bent by the ring to about 155\u00b0", size=12, fill=GOLD))
    co, sx, sy, sw, sh = cos[2]
    if "triazole" in co:
        px, py = sx + co["triazole"][0], sy + co["triazole"][1]
        s.append(circle(px, py, 28, stroke=PINK, w=1.3, op=0.75))
        s.append(line(px + 20, py + 20, px + 56, py + 50, stroke=PINK, w=1.2))
        s.append(txt(px + 60, py + 54, "the new ring", size=12, fill=PINK))

    if tall:
        s.append(txt(W / 2, 474, "+", size=28, fill=MUTED, anchor="middle"))
        s.append('<line x1="%.1f" y1="736" x2="%.1f" y2="788" stroke="%s" stroke-width="2" '
                 'marker-end="url(#ah)"/>' % (W / 2, W / 2, INK))
        s.append(txt(W / 2 + 16, 768, "no catalyst, blood, 37 \u00b0C", size=12.5, fill=MUTED))
    else:
        s.append(txt(462, 250, "+", size=28, fill=MUTED, anchor="middle"))
        s.append('<line x1="770" y1="244" x2="876" y2="244" stroke="%s" stroke-width="2" '
                 'marker-end="url(#ah)"/>' % INK)
        s.append(txt(823, 228, "no catalyst", size=12.5, fill=MUTED, anchor="middle"))
        s.append(txt(823, 270, "blood, 37 \u00b0C", size=12.5, fill=MUTED, anchor="middle"))

    s.append(schematic_tag(W - 32 - 74, H - 16))
    s.append("</svg>")
    name = "ucsd-spaac-tall.svg" if tall else "ucsd-spaac.svg"
    (OUT / name).write_text("".join(s), encoding="utf-8")


if __name__ == "__main__":
    build_two_step()
    build_two_step(suffix="t", stacked=True)
    build_spaac()
    build_spaac(tall=True)
    for f in ("ucsd-two-step.svg", "ucsd-two-step-tall.svg", "ucsd-spaac.svg",
              "ucsd-spaac-tall.svg"):
        print("wrote", OUT / f, (OUT / f).stat().st_size, "bytes")
