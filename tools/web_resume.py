"""Make the web copy of a resume PDF: drop the phone number from the contact line, keep everything else.

    python tools/web_resume.py <source.pdf>   ->  assets/Kyle_Hunady_Resume.pdf

The name and contact line are redacted and rewritten in Aptos (Word's font, from the local cloud-font cache) at the same
size, centred, with mailto/https links. It is inserted with overlay=False so it lands FIRST in the content
stream: stream-order extractors (pypdf, many ATS parsers) then read name -> contact -> education, not contact last.
"""
import glob, sys, fitz

SRC = sys.argv[1]; OUT = "assets/Kyle_Hunady_Resume.pdf"
PARTS = ["Pasadena, CA", "U.S. Citizen", "khunady@caltech.edu", "linkedin.com/in/kylehunady", "github.com/kyle-hunady"]
LINKS = {"khunady@caltech.edu": "mailto:khunady@caltech.edu",
         "linkedin.com/in/kylehunady": "https://www.linkedin.com/in/kylehunady",
         "github.com/kyle-hunady": "https://github.com/kyle-hunady"}
reg = next(f for f in glob.glob(r"C:/Users/*/AppData/Local/Microsoft/FontCache/4/CloudFonts/Aptos/*.ttf")
           if fitz.Font(fontfile=f).name.strip() == "Aptos Regular")
d = fitz.open(SRC); p = d[0]
spans = [s for b in p.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]]
span = next(s for s in spans if "Pasadena" in s["text"])
name = [s for s in spans if s["bbox"][3] <= span["bbox"][1] + 1 and s["text"].strip()]   # the small-caps name pieces above it
r = fitz.Rect(span["bbox"]); sz = span["size"]
p.add_redact_annot(fitz.Rect(r.x0 - 1, r.y0 + 0.5, r.x1 + 1, r.y1))
for s in name: p.add_redact_annot(fitz.Rect(s["bbox"]))
p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
txt = "  |  ".join(PARTS); font = fitz.Font(fontfile=reg)
w = font.text_length(txt, sz); x = (p.rect.width - w) / 2; y = span["origin"][1]
# one text stream, written in reading order (name, then contact) and placed FIRST in the page content
tw = fitz.TextWriter(p.rect)
for s in name: tw.append(s["origin"], s["text"], font=font, fontsize=s["size"])
tw.append((x, y), txt, font=font, fontsize=sz)
tw.write_text(p, overlay=False)
for t, u in LINKS.items():
    off = font.text_length(txt[:txt.index(t)], sz)
    p.insert_link({"kind": fitz.LINK_URI, "from": fitz.Rect(x + off, r.y0, x + off + font.text_length(t, sz), r.y1), "uri": u})
d.set_metadata({**d.metadata, "title": "Kyle Hunady - Resume", "author": "Kyle Hunady"})
d.save(OUT, garbage=3, deflate=True)
assert not any(c.isdigit() and "383" in pg.get_text() for pg in fitz.open(OUT) for c in "3"), "phone still present"
print("wrote", OUT)
