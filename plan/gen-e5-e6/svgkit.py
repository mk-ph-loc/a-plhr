"""Μικρό εργαλείο SVG για σχήματα ωρών (δικά μας, όχι του βιβλίου)."""
import html, subprocess, pathlib
COL = {"b": ("#DEEBF7", "#2E75B6"), "g": ("#E2F0D9", "#548235"), "o": ("#FCE4D6", "#C55A11"),
       "p": ("#EDE4F5", "#7030A0"), "y": ("#FFF2CC", "#BF9000"), "r": ("#FBE5E5", "#C00000"), "w": ("#FFFFFF", "#7F7F7F"), "k": ("#F2F2F2", "#595959")}
class Svg:
    def __init__(self, w, h): self.w, self.h, self.p = w, h, []
    def box(self, x, y, w, h, text, c="b", size=22, bold=False, rx=14, dash=False):
        f, l = COL[c]
        self.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" stroke="{l}" stroke-width="3"' + (' stroke-dasharray="8 6"' if dash else "") + "/>")
        lines = text.split("\n"); n = len(lines)
        for i, t in enumerate(lines):
            self.text(x + w / 2, y + h / 2 + (i - (n - 1) / 2) * (size * 1.25) + size * 0.35, t, size, bold=bold or (i == 0 and n > 1 and False), color="#1f1f1f")
    def text(self, x, y, t, size=22, anchor="middle", bold=False, color="#1f1f1f"):
        self.p.append(f'<text x="{x}" y="{y}" font-family="Carlito, Calibri, Arial, sans-serif" font-size="{size}" text-anchor="{anchor}"'
                      f' fill="{color}"' + (' font-weight="bold"' if bold else "") + f">{html.escape(t)}</text>")
    def arrow(self, x1, y1, x2, y2, color="#595959", label=None, size=18):
        self.p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="3.5" marker-end="url(#ah)"/>')
        if label: self.text((x1 + x2) / 2, (y1 + y2) / 2 - 8, label, size)
    def line(self, x1, y1, x2, y2, color="#7F7F7F", w=2): self.p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}"/>')
    def raw(self, s): self.p.append(s)
    def save(self, path):
        path = pathlib.Path(path); path.parent.mkdir(parents=True, exist_ok=True)
        s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}">'
             '<defs><marker id="ah" markerWidth="6" markerHeight="5" refX="5.5" refY="2.5" orient="auto"><polygon points="0 0,6 2.5,0 5" fill="#595959"/></marker></defs>'
             f'<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>' + "".join(self.p) + "</svg>")
        path.write_text(s, encoding="utf-8")
        subprocess.run(["node", str(__import__("pathlib").Path(__file__).resolve().parent / "svg2png.js"), str(path), str(path.with_suffix(".png")), "2.5"], check=True, cwd=str(__import__("pathlib").Path(__file__).resolve().parent))
