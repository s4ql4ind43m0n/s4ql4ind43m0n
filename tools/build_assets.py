"""Build every profile graphic (dark + light) from one set of design tokens.

Text is converted to vector outlines (Inter / JetBrains Mono, SIL OFL) because
SVGs rendered through GitHub <img> tags cannot load web fonts. Logos come from
Simple Icons (CC0) and Devicon (MIT); see tools/icons/*LICENSE*.

Run:  <venv>/bin/python tools/build_assets.py <output assets dir>
Needs: fonttools, uharfbuzz.
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
ICONS = ROOT / "icons"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "assets"

W = 880  # design width; GitHub scales images to the README column


# --------------------------------------------------------------------------- tokens
TOKENS = {
    "dark": dict(
        page="#0D1117", surface="#161B22", raised="#1C2330", navy="#10172D",
        border="#30363D", line="#334155", text="#E6EDF3", muted="#8B9CB7", faint="#5B6B84",
        blue="#58A6FF", cyan="#22D3EE", teal="#2DD4BF", emerald="#3FB950",
        violet="#A78BFA", gold="#F0B849", grid="#22304A",
        hero_a="#10172D", hero_b="#0E2233", tint=0.14,
    ),
    "light": dict(
        page="#FFFFFF", surface="#F6F8FA", raised="#FFFFFF", navy="#EEF3FB",
        border="#D0D7DE", line="#C9D4E3", text="#1F2328", muted="#57606A", faint="#8C959F",
        blue="#0969DA", cyan="#0E7490", teal="#0F766E", emerald="#1A7F37",
        violet="#6D28D9", gold="#9A6700", grid="#DCE4EF",
        hero_a="#F5F8FF", hero_b="#E8F5F3", tint=0.10,
    ),
}
ACCENT = {  # discipline -> token
    "data": "blue", "software": "teal", "ai": "violet",
    "bi": "gold", "devops": "emerald", "product": "cyan",
}


# --------------------------------------------------------------------------- text
def _num(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


class Face:
    def __init__(self, path: Path):
        data = path.read_bytes()
        self.hb_face = hb.Face(hb.Blob(data))
        self.hb_font = hb.Font(self.hb_face)
        self.upem = self.hb_face.upem
        tt = TTFont(path)
        self.glyphs = tt.getGlyphSet()
        self.order = tt.getGlyphOrder()

    def shape(self, text: str):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb_font, buf, {"kern": True, "liga": True, "calt": True})
        return buf.glyph_infos, buf.glyph_positions

    def width(self, text: str, size: float, ls: float = 0.0) -> float:
        _, pos = self.shape(text)
        return sum(p.x_advance for p in pos) * size / self.upem + ls * max(len(pos) - 1, 0)

    def glyph_uses(self, key: str, text: str, x: float, y: float, size: float, ls: float = 0.0) -> str:
        """Each glyph is defined once per SVG (font units) and placed with <use>."""
        infos, pos = self.shape(text)
        k = size / self.upem
        cx, out = x, []
        for info, p in zip(infos, pos):
            name = self.order[info.codepoint]
            gid = GLYPH_DEFS.get((key, name))
            if gid is None:
                pen = SVGPathPen(self.glyphs, ntos=lambda v: str(round(v)))
                self.glyphs[name].draw(pen)
                cmd = pen.getCommands()
                gid = f"{key[0]}{key[-3]}{len(GLYPH_DEFS):x}" if cmd else ""
                GLYPH_DEFS[(key, name)] = gid
                if cmd:
                    GLYPH_PATHS.append(f'<path id="{gid}" d="{cmd}"/>')
            if gid:
                out.append(f'<use href="#{gid}" transform="matrix({k:.5f} 0 0 {-k:.5f} {_num(cx + p.x_offset * k)} {_num(y - p.y_offset * k)})"/>')
            cx += p.x_advance * k + ls
        return "".join(out)


GLYPH_DEFS: dict = {}
GLYPH_PATHS: list = []


FACES = {f"inter{w}": Face(FONTS / f"Inter-{w}.ttf") for w in (400, 500, 600, 700, 800)}
FACES.update({f"mono{w}": Face(FONTS / f"JetBrainsMono-{w}.ttf") for w in (500, 600)})


def text(s, x, y, size, fill, face="inter400", anchor="start", ls=0.0, opacity=None, cls=None):
    f = FACES[face]
    w = f.width(s, size, ls)
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    attrs = f' fill="{fill}"'
    if opacity is not None:
        attrs += f' opacity="{opacity}"'
    if cls:
        attrs += f' class="{cls}"'
    return f'<g{attrs}>{f.glyph_uses(face, s, x, y, size, ls)}</g>'


def tw(s, size, face="inter400", ls=0.0):
    return FACES[face].width(s, size, ls)


def wrap(s, size, face, max_w):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        trial = f"{cur} {wd}".strip()
        if tw(trial, size, face) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    lines.append(cur)
    return lines


# --------------------------------------------------------------------------- colour helpers
def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _lum(h):
    def c(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (c(v) for v in _rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def mix(a, b, t):
    ra, rb = _rgb(a), _rgb(b)
    return "#" + "".join(f"{round((x + (y - x) * t) * 255):02X}" for x, y in zip(ra, rb))


# --------------------------------------------------------------------------- icons
LOGOS = {  # key: (source file, brand hex or None)
    "python": ("si-python", "3776AB"), "sql": (None, None), "javascript": ("si-javascript", "F7DF1E"),
    "typescript": ("si-typescript", "3178C6"), "html": ("si-html5", "E34F26"), "css": ("si-css", "663399"),
    "postgresql": ("si-postgresql", "4169E1"), "mysql": ("si-mysql", "4479A1"), "sqlite": ("si-sqlite", "003B57"),
    "duckdb": ("si-duckdb", "FFF000"), "clickhouse": ("si-clickhouse", "FFCC01"),
    "databricks": ("si-databricks", "FF3621"), "spark": ("si-apachespark", "E25A1C"),
    "fastapi": ("si-fastapi", "009688"), "sqlalchemy": ("si-sqlalchemy", "D71F00"),
    "pydantic": ("si-pydantic", "E92063"), "pandas": ("si-pandas", "150458"), "numpy": ("si-numpy", "013243"),
    "jupyter": ("si-jupyter", "F37626"), "docker": ("si-docker", "2496ED"), "linux": ("si-linux", "FCC624"),
    "git": ("si-git", "F03C2E"), "actions": ("si-githubactions", "2088FF"), "github": ("si-github", "181717"),
    "react": ("si-react", "61DAFB"), "shopify": ("si-shopify", "7AB55C"), "wordpress": ("si-wordpress", "21759B"),
    "figma": ("si-figma", "F24E1E"), "claude": ("si-claude", "D97757"), "django": ("si-django", "092E20"),
    "vite": ("si-vite", "9135FF"), "tailwind": ("si-tailwindcss", "06B6D4"),
}


def _icon_paths(stem):
    raw = (ICONS / f"{stem}.svg").read_text()
    return re.findall(r'<path[^>]*\sd="([^"]+)"', raw)


def logo(key, x, y, size, t, bg):
    """Brand logo at (x, y) top-left, recoloured only when contrast is too low."""
    if key == "aws":
        raw = (ICONS / "dv-aws.svg").read_text()
        parts = re.findall(r'<path fill="([^"]+)" d="([^"]+)"', raw)
        k = size / 128
        out = [f'<g transform="translate({_num(x)} {_num(y)}) scale({k:.4f})">']
        for fill, d in parts:
            col = t["text"] if fill.lower() in ("#252f3e", "#232f3e") else "#FF9900"
            out.append(f'<path fill="{col}" d="{d}"/>')
        return "".join(out) + "</g>"
    if key in GLYPHS:
        return GLYPHS[key](x, y, size, t)
    stem, hexv = LOGOS[key]
    col = "#" + hexv
    if contrast(col, bg) < 2.6:
        col = t["text"]
    k = size / 24
    d = "".join(_icon_paths(stem))
    return f'<path fill="{col}" transform="translate({_num(x)} {_num(y)}) scale({k:.4f})" d="{d}"/>'


# Original glyphs for tools with no licensed logo available (kept deliberately generic).
def _g_powerbi(x, y, s, t):
    c = "#F2C811" if contrast("#F2C811", t["surface"]) > 2.6 else t["gold"]
    u = s / 24
    bars = [(3, 13, 4, 8), (9, 8, 4, 13), (15, 3, 4, 18)]
    return "".join(f'<rect x="{_num(x + a * u)}" y="{_num(y + b * u)}" width="{_num(w * u)}" height="{_num(h * u)}" rx="{_num(u)}" fill="{c}" opacity="{0.55 + i * 0.22:.2f}"/>' for i, (a, b, w, h) in enumerate(bars))


def _g_delta(x, y, s, t):
    u = s / 24
    c = t["cyan"]
    return (f'<path d="M{_num(x + 12 * u)} {_num(y + 2.5 * u)}L{_num(x + 22 * u)} {_num(y + 20.5 * u)}H{_num(x + 2 * u)}Z" '
            f'fill="none" stroke="{c}" stroke-width="{_num(2.2 * u)}" stroke-linejoin="round"/>'
            f'<path d="M{_num(x + 12 * u)} {_num(y + 10 * u)}L{_num(x + 16.2 * u)} {_num(y + 17.6 * u)}H{_num(x + 7.8 * u)}Z" fill="{c}" opacity=".6"/>')


def _g_sql(x, y, s, t):
    u = s / 24
    c = t["blue"]
    cx = x + 12 * u
    return (f'<ellipse cx="{_num(cx)}" cy="{_num(y + 5 * u)}" rx="{_num(8 * u)}" ry="{_num(3 * u)}" fill="none" stroke="{c}" stroke-width="{_num(2 * u)}"/>'
            f'<path d="M{_num(x + 4 * u)} {_num(y + 5 * u)}V{_num(y + 19 * u)}c0 {_num(1.7 * u)} {_num(3.6 * u)} {_num(3 * u)} {_num(8 * u)} {_num(3 * u)}s{_num(8 * u)} {_num(-1.3 * u)} {_num(8 * u)} {_num(-3 * u)}V{_num(y + 5 * u)}" fill="none" stroke="{c}" stroke-width="{_num(2 * u)}"/>'
            f'<path d="M{_num(x + 4 * u)} {_num(y + 12 * u)}c0 {_num(1.7 * u)} {_num(3.6 * u)} {_num(3 * u)} {_num(8 * u)} {_num(3 * u)}s{_num(8 * u)} {_num(-1.3 * u)} {_num(8 * u)} {_num(-3 * u)}" fill="none" stroke="{c}" stroke-width="{_num(2 * u)}"/>')


def _g_badge(label, colkey):
    def f(x, y, s, t):
        c = t[colkey]
        return (f'<rect x="{_num(x)}" y="{_num(y)}" width="{_num(s)}" height="{_num(s)}" rx="{_num(s * .22)}" fill="{c}" opacity=".18"/>'
                + text(label, x + s / 2, y + s * 0.68, s * 0.42, c, "mono600", "middle"))
    return f


def _g_matplotlib(x, y, s, t):
    u = s / 24
    pts = [(3, 18), (8, 11), (12, 14), (17, 6), (21, 9)]
    d = "M" + " L".join(f"{_num(x + a * u)} {_num(y + b * u)}" for a, b in pts)
    return (f'<path d="M{_num(x + 2 * u)} {_num(y + 21 * u)}H{_num(x + 22 * u)}M{_num(x + 2 * u)} {_num(y + 21 * u)}V{_num(y + 3 * u)}" stroke="{t["muted"]}" stroke-width="{_num(1.6 * u)}" fill="none"/>'
            f'<path d="{d}" stroke="#11557C" stroke-width="{_num(2.2 * u)}" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'.replace("#11557C", "#11557C" if contrast("#11557C", t["surface"]) > 2.6 else t["blue"]))


def _g_spark4(colkey):
    def f(x, y, s, t):
        u = s / 24
        c = t[colkey]
        cx, cy = x + 12 * u, y + 12 * u
        d = (f"M{_num(cx)} {_num(cy - 10 * u)}C{_num(cx + 1.2 * u)} {_num(cy - 3 * u)} {_num(cx + 3 * u)} {_num(cy - 1.2 * u)} {_num(cx + 10 * u)} {_num(cy)}"
             f"C{_num(cx + 3 * u)} {_num(cy + 1.2 * u)} {_num(cx + 1.2 * u)} {_num(cy + 3 * u)} {_num(cx)} {_num(cy + 10 * u)}"
             f"C{_num(cx - 1.2 * u)} {_num(cy + 3 * u)} {_num(cx - 3 * u)} {_num(cy + 1.2 * u)} {_num(cx - 10 * u)} {_num(cy)}"
             f"C{_num(cx - 3 * u)} {_num(cy - 1.2 * u)} {_num(cx - 1.2 * u)} {_num(cy - 3 * u)} {_num(cx)} {_num(cy - 10 * u)}Z")
        return f'<path d="{d}" fill="{c}"/>'
    return f


GLYPHS = {
    "powerbi": _g_powerbi, "delta": _g_delta, "sql": _g_sql, "matplotlib": _g_matplotlib,
    "dax": _g_badge("fx", "gold"), "powerquery": _g_badge("PQ", "gold"), "liquid": _g_badge("{%", "teal"),
    "llm": _g_spark4("violet"), "prompt": _g_badge(">_", "violet"), "rest": _g_badge("{}", "teal"),
    "etl": _g_badge("ETL", "blue"),
}


# --------------------------------------------------------------------------- svg shell
def svg(w, h, body, title, desc, style=""):
    st = f"<style>{style}</style>" if style else ""
    defs = f'<defs>{"".join(GLYPH_PATHS)}</defs>' if GLYPH_PATHS else ""
    GLYPH_DEFS.clear()
    GLYPH_PATHS.clear()
    body = defs + body
    title, desc = (v.replace("&", "&amp;").replace("<", "&lt;") for v in (title, desc))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="t d"><title id="t">{title}</title><desc id="d">{desc}</desc>{st}{body}</svg>')


REDUCED = "@media (prefers-reduced-motion: reduce){.anim,.pkt{animation:none!important}.pkt{display:none}}"


def card(x, y, w, h, t, r=14, fill=None, stroke=None):
    return f'<rect x="{_num(x)}" y="{_num(y)}" width="{_num(w)}" height="{_num(h)}" rx="{r}" fill="{fill or t["surface"]}" stroke="{stroke or t["border"]}"/>'


# --------------------------------------------------------------------------- 1. hero
def hero(mode):
    t = TOKENS[mode]
    H = 300
    b = [f'<defs><linearGradient id="hb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["hero_a"]}"/><stop offset="1" stop-color="{t["hero_b"]}"/></linearGradient>'
         f'<linearGradient id="acc" x1="0" x2="1"><stop offset="0" stop-color="{t["blue"]}"/><stop offset=".5" stop-color="{t["teal"]}"/><stop offset="1" stop-color="{t["violet"]}"/></linearGradient>'
         f'<radialGradient id="fade" cx=".78" cy=".45" r=".7"><stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
         f'<mask id="gm"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>'
         f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>',
         f'<g clip-path="url(#clip)"><rect width="{W}" height="{H}" fill="url(#hb)"/>']
    grid = "".join(f"M{x} 0V{H}" for x in range(0, W + 1, 40)) + "".join(f"M0 {y}H{W}" for y in range(0, H + 1, 40))
    b.append(f'<path d="{grid}" stroke="{t["grid"]}" stroke-width="1" mask="url(#gm)"/>')
    # DAG on the right: source -> ingest -> model -> serve
    nodes = {
        "a": (560, 70, "blue", "src"), "b": (560, 150, "blue", "api"), "c": (560, 230, "blue", "csv"),
        "d": (660, 150, "teal", "ingest"), "e": (760, 100, "violet", "model"), "f": (760, 200, "gold", "serve"),
        "g": (842, 150, "emerald", "ship"),
    }
    edges = [("a", "d"), ("b", "d"), ("c", "d"), ("d", "e"), ("d", "f"), ("e", "g"), ("f", "g")]
    paths = []
    for i, (p, q) in enumerate(edges):
        x1, y1 = nodes[p][:2]
        x2, y2 = nodes[q][:2]
        mx = (x1 + x2) / 2
        d = f"M{x1} {y1}H{mx}V{y2}H{x2}"
        paths.append(d)
        b.append(f'<path d="{d}" fill="none" stroke="{t["line"]}" stroke-width="1.6"/>')
    for i, d in enumerate(paths):
        col = t[nodes[edges[i][0]][2]]
        dur = 3.2 + (i % 3) * 0.6
        b.append(f'<circle class="pkt" r="2.6" fill="{col}"><animateMotion dur="{dur}s" begin="{i * 0.45:.2f}s" repeatCount="indefinite" path="{d}" keyPoints="0;1" keyTimes="0;1" calcMode="linear"/></circle>')
    for k, (x, y, c, lab) in nodes.items():
        col = t[c]
        b.append(f'<circle cx="{x}" cy="{y}" r="11" fill="{col}" opacity=".16" class="anim glow" style="animation-delay:{(ord(k) - 97) * 0.5:.1f}s"/>'
                 f'<circle cx="{x}" cy="{y}" r="5" fill="{col}"/>')
        b.append(text(lab, x, y + 26, 10.5, t["muted"], "mono500", "middle"))
    # copy block
    b.append(text("SOFTWARE · DATA · INTELLIGENCE", 48, 66, 12, t["teal"], "mono600", ls=2.4))
    b.append(text("Syed Saqlain Bukhari", 46, 122, 42, t["text"], "inter800", ls=-0.6))
    b.append(text("Data & Software Engineer", 47, 160, 24, t["blue"], "inter600", ls=-0.2))
    b.append(f'<rect x="48" y="180" width="420" height="3" rx="1.5" fill="url(#acc)"/>')
    b.append(f'<rect class="anim sweep" x="48" y="180" width="70" height="3" rx="1.5" fill="{t["text"]}" opacity=".55"/>')
    b.append(text("Python  ·  SQL  ·  Data Engineering  ·  Applied AI", 48, 214, 16, t["text"], "inter500"))
    b.append(text("Building software. Engineering data. Automating workflows.", 48, 244, 14, t["muted"], "inter400"))
    b.append(text("LAHORE, PAKISTAN", 48, 274, 10.5, t["faint"], "mono500", ls=1.6))
    b.append("</g>")
    b.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="{t["border"]}"/>')
    style = (".glow{animation:glow 4s ease-in-out infinite}@keyframes glow{0%,100%{opacity:.10}50%{opacity:.32}}"
             ".sweep{animation:sweep 6s ease-in-out infinite}@keyframes sweep{0%{transform:translateX(0);opacity:0}15%{opacity:.55}85%{opacity:.55}100%{transform:translateX(350px);opacity:0}}"
             + REDUCED)
    return svg(W, H, "".join(b), "Syed Saqlain Bukhari, Data and Software Engineer",
               "Python, SQL, Data Engineering and Applied AI. Building software, engineering data and automating workflows. Based in Lahore, Pakistan.", style)


# --------------------------------------------------------------------------- 2. engineering focus
FOCUS = [
    ("data", "Data Engineering", "PRIMARY", "ETL/ELT pipelines, dimensional models and medallion layers in SQL and Python.", "db"),
    ("software", "Software Engineering", "PRIMARY", "Python back ends with FastAPI, SQLAlchemy and REST APIs, plus web front ends.", "code"),
    ("bi", "Business Intelligence", "CORE", "Power BI data models, DAX measures and KPI reporting on validated data.", "chart"),
    ("ai", "AI & Workflow Automation", "APPLIED", "LLM-assisted development, structured prompting and checked, human-reviewed output.", "spark"),
    ("devops", "DevOps & Infrastructure", "GROWING", "Linux, Docker and Git, with CI/CD in GitHub Actions to an AWS staging stack.", "loop"),
    ("product", "Digital Product Engineering", "COMMERCIAL", "Shopify storefronts, UX audits, technical SEO and responsive interfaces.", "layout"),
]


def focus_icon(kind, x, y, c):
    s = f'fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "db":
        return (f'<ellipse cx="{x}" cy="{y - 7}" rx="9" ry="3.5" {s}/><path d="M{x - 9} {y - 7}v14c0 2 4 3.5 9 3.5s9-1.5 9-3.5v-14" {s}/>'
                f'<path d="M{x - 9} {y}c0 2 4 3.5 9 3.5s9-1.5 9-3.5" {s}/>')
    if kind == "code":
        return f'<path d="M{x - 4} {y - 8}l-7 8 7 8M{x + 4} {y - 8}l7 8-7 8M{x + 2} {y - 11}l-4 22" {s}/>'
    if kind == "chart":
        return f'<path d="M{x - 10} {y + 10}h20M{x - 6} {y + 6}v-6M{x} {y + 6}v-14M{x + 6} {y + 6}v-9" {s}/>'
    if kind == "spark":
        return (f'<path d="M{x - 2} {y - 10}c1 6 3 8 9 9-6 1-8 3-9 9-1-6-3-8-9-9 6-1 8-3 9-9z" {s}/>'
                f'<path d="M{x + 8} {y - 11}v4M{x + 6} {y - 9}h4" {s}/>')
    if kind == "loop":
        return (f'<path d="M{x - 3} {y}c-3-4-5-6-8-6a6 6 0 0 0 0 12c3 0 5-2 8-6s5-6 8-6a6 6 0 0 1 0 12c-3 0-5-2-8-6z" {s}/>')
    if kind == "layout":
        return f'<rect x="{x - 10}" y="{y - 9}" width="20" height="18" rx="3" {s}/><path d="M{x - 10} {y - 3}h20M{x - 3} {y - 3}v12" {s}/>'
    return ""


def focus(mode, w=W):
    t = TOKENS[mode]
    ncol = 2 if w > 600 else 1
    gap = 16 if ncol == 2 else 12
    cw, ch = (w - gap * (ncol - 1)) / ncol, 118
    nrow = math.ceil(len(FOCUS) / ncol)
    H = nrow * ch + (nrow - 1) * gap
    b = []
    for i, (acc, title, tag, desc, ico) in enumerate(FOCUS):
        col, row = i % ncol, i // ncol
        x, y = col * (cw + gap), row * (ch + gap)
        c = t[ACCENT[acc]]
        b.append(card(x + .5, y + .5, cw - 1, ch - 1, t))
        b.append(f'<rect x="{x + 22}" y="{y + 22}" width="44" height="44" rx="11" fill="{c}" opacity="{t["tint"] + .04}"/>')
        b.append(focus_icon(ico, x + 44, y + 44, c))
        b.append(text(title, x + 82, y + 42, 17.5, t["text"], "inter700", ls=-0.1))
        tagw = tw(tag, 10, "mono600", 1.2) + 16
        b.append(f'<rect x="{_num(x + cw - 20 - tagw)}" y="{y + ch - 32}" width="{_num(tagw)}" height="20" rx="10" fill="none" stroke="{c}" opacity=".7"/>')
        b.append(text(tag, x + cw - 20 - tagw / 2, y + ch - 18.5, 10, c, "mono600", "middle", ls=1.2))
        for j, line in enumerate(wrap(desc, 13.5, "inter400", cw - 82 - 22)):
            b.append(text(line, x + 82, y + 68 + j * 21, 13.5, t["muted"], "inter400"))
        b.append(f'<rect x="{x + 22}" y="{y + ch - 3}" width="44" height="3" rx="1.5" fill="{c}"/>')
    alt = "; ".join(f"{ti}: {d}" for _, ti, _, d, _ in FOCUS)
    return svg(w, int(H), "".join(b), "Engineering focus areas", alt)


# --------------------------------------------------------------------------- 3. technology ecosystem
# usage: P = professional work, I = independent projects, L = currently learning
STACK = [
    ("Languages", "software", [("python", "Python", "P"), ("sql", "SQL", "P"), ("javascript", "JavaScript", "P"),
                               ("typescript", "TypeScript", "I"), ("html", "HTML", "P"), ("css", "CSS", "P"), ("liquid", "Liquid", "P")]),
    ("Data engineering", "data", [("postgresql", "PostgreSQL", "I"), ("mysql", "MySQL", "I"), ("sqlite", "SQLite", "I"),
                                  ("duckdb", "DuckDB", "I"), ("clickhouse", "ClickHouse", "I"), ("databricks", "Databricks", "I"),
                                  ("delta", "Delta Lake", "L"), ("spark", "Apache Spark", "L")]),
    ("Analytics & BI", "bi", [("powerbi", "Power BI", "P"), ("dax", "DAX", "P"), ("powerquery", "Power Query", "P"),
                              ("pandas", "pandas", "P"), ("numpy", "NumPy", "I"), ("matplotlib", "Matplotlib", "I"), ("jupyter", "Jupyter", "I")]),
    ("Back end", "software", [("fastapi", "FastAPI", "I"), ("sqlalchemy", "SQLAlchemy", "I"), ("pydantic", "Pydantic", "I"),
                              ("rest", "REST APIs", "I"), ("react", "React", "I"), ("django", "Django", "L")]),
    ("DevOps & cloud", "devops", [("linux", "Linux", "P"), ("docker", "Docker", "P"), ("git", "Git", "P"),
                                  ("actions", "GitHub Actions", "I"), ("aws", "AWS", "I")]),
    ("Product & AI", "product", [("shopify", "Shopify", "P"), ("wordpress", "WordPress", "P"), ("figma", "Figma", "P"),
                                 ("llm", "LLM workflows", "P"), ("claude", "Claude", "P"), ("prompt", "Prompt engineering", "P")]),
]


def usage_mark(u, x, y, c, t):
    if u == "P":
        return f'<circle cx="{_num(x)}" cy="{_num(y)}" r="3.4" fill="{c}"/>'
    if u == "I":
        return f'<circle cx="{_num(x)}" cy="{_num(y)}" r="3" fill="none" stroke="{c}" stroke-width="1.5"/>'
    return f'<circle cx="{_num(x)}" cy="{_num(y)}" r="3" fill="none" stroke="{t["faint"]}" stroke-width="1.4" stroke-dasharray="2 1.6"/>'


def stack(mode, w=W):
    t = TOKENS[mode]
    narrow = w <= 600
    label_w, x0, chip_h, gapx, gapy = 140, (14 if narrow else 152), 34, 7, 9
    b, y = [], 8
    for name, acc, items in STACK:
        c = t[ACCENT[acc]]
        if narrow:
            b.append(text(name.upper(), 14, y + 12, 11, c, "mono600", ls=1.3))
            y += 22
        rows_start = y
        x = x0
        for key, lab, u in items:
            cw = 10 + 18 + 8 + tw(lab, 12.5, "inter500") + 19
            if x + cw > w:
                x = x0
                y += chip_h + gapy
            b.append(card(x + .5, y + .5, cw - 1, chip_h - 1, t, r=9))
            b.append(logo(key, x + 10, y + 8, 18, t, t["surface"]))
            b.append(text(lab, x + 36, y + 21.5, 12.5, t["text"], "inter500"))
            b.append(usage_mark(u, x + cw - 10.5, y + chip_h / 2, c, t))
            x += cw + gapx
        mid = (rows_start + y + chip_h) / 2
        top = rows_start - (22 if narrow else 0)
        b.append(f'<rect x="0" y="{_num(top + 4)}" width="3" height="{_num(y + chip_h - top - 8)}" rx="1.5" fill="{c}"/>')
        if not narrow:
            b.append(text(name.upper(), 14, mid + 4, 10.5, c, "mono600", ls=1.3))
        y += chip_h + 22
    # legend
    y += 2
    b.append(f'<path d="M0 {y}H{w}" stroke="{t["border"]}"/>')
    lx, ly = 0, y
    for u, lab in (("P", "Used in professional work"), ("I", "Built in independent projects"), ("L", "Currently learning")):
        if narrow:
            lx = 0
        b.append(usage_mark(u, lx + 6, ly + 24, t["muted"], t))
        b.append(text(lab, lx + 16, ly + 28, 12, t["muted"], "inter400"))
        lx += 16 + tw(lab, 12, "inter400") + 28
        if narrow:
            ly += 22
    H = (ly + 20) if narrow else (y + 42)
    alt = " | ".join(f"{n}: " + ", ".join(f"{l} ({ {'P': 'professional', 'I': 'projects', 'L': 'learning'}[u]})" for _, l, u in it) for n, _, it in STACK)
    return svg(w, int(H), "".join(b), "Technology ecosystem grouped by purpose", alt)


# --------------------------------------------------------------------------- 4. project cards
PROJECTS = {
    "taskflow-nexus": dict(acc="software", cat="SOFTWARE ENGINEERING", title="TaskFlow Nexus",
                           line="Full-stack task and project manager: FastAPI REST API with a React dashboard.",
                           facts=["17 REST endpoints", "53 automated tests", "SQLite + PostgreSQL"],
                           logos=[("python", "Python"), ("fastapi", "FastAPI"), ("sqlalchemy", "SQLAlchemy"), ("postgresql", "PostgreSQL"), ("docker", "Docker"), ("react", "React"), ("typescript", "TypeScript")],
                           status="FUNCTIONAL DEMONSTRATION", motif="layers"),
    "wordpress-ecs": dict(acc="devops", cat="DEVOPS & CLOUD", title="WordPress on AWS ECS Fargate",
                          line="Containerised WordPress staging stack with keyless CI/CD from GitHub Actions.",
                          facts=["OIDC, no stored AWS keys", "ARM64 Fargate", "5 ops documents"],
                          logos=[("aws", "AWS"), ("docker", "Docker"), ("actions", "GitHub Actions"), ("linux", "Linux"), ("wordpress", "WordPress"), ("mysql", "MySQL")],
                          status="STAGING · DOCUMENTED", motif="containers"),
    "mercury-data-platform": dict(acc="data", cat="DATA ENGINEERING", title="Mercury Data Platform",
                                  line="Pricing-intelligence warehouse on DuckDB, runnable end to end.",
                                  facts=["Star schema: 9 dims, 4 facts", "5 analytics views", "208 data-quality tests"],
                                  logos=[("duckdb", "DuckDB"), ("sql", "SQL"), ("python", "Python"), ("pandas", "pandas"), ("actions", "GitHub Actions")],
                                  status="FUNCTIONAL DEMONSTRATION", motif="medallion"),
    "digital-product-engineering-case-studies": dict(acc="product", cat="DIGITAL PRODUCT ENGINEERING", title="Edifier Pakistan Storefront",
                          line="Shopify storefront modernisation for edifier.pk, delivered in reviewed iterations.",
                          facts=["Live since 27 Nov 2026", "Dev themes only", "6 test widths"],
                          logos=[("shopify", "Shopify"), ("liquid", "Liquid"), ("html", "HTML"), ("css", "CSS"), ("javascript", "JavaScript"), ("figma", "Figma")],
                          status="LIVE · ACTIVE DEVELOPMENT", motif="flow"),
}


def motif(kind, x, y, t, c):
    o = []
    if kind == "layers":
        for i, lab in enumerate(("React UI", "FastAPI", "SQLAlchemy", "SQLite · Postgres")):
            yy = y + i * 30
            o.append(f'<rect x="{x}" y="{yy}" width="150" height="22" rx="6" fill="{c}" opacity="{0.10 + i * 0.07:.2f}" stroke="{c}" stroke-opacity=".5"/>')
            o.append(text(lab, x + 75, yy + 15, 10.5, t["text"], "mono500", "middle"))
    elif kind == "flow":
        for i, lab in enumerate(("audit", "dev theme", "client review", "owner publishes")):
            yy = y + i * 29
            o.append(f'<rect x="{x}" y="{yy}" width="150" height="22" rx="11" fill="{c}" opacity="{0.08 + i * 0.06:.2f}" stroke="{c}" stroke-opacity=".45"/>')
            o.append(text(lab, x + 75, yy + 15, 10.5, t["text"], "mono500", "middle"))
    elif kind == "containers":
        o.append(f'<rect x="{x}" y="{y}" width="150" height="112" rx="8" fill="none" stroke="{c}" stroke-dasharray="4 3" opacity=".7"/>')
        o.append(text("ECS FARGATE", x + 10, y + 16, 9, c, "mono600", ls=1))
        for i, lab in enumerate(("nginx", "php-fpm", "mysql")):
            yy = y + 26 + i * 27
            o.append(f'<rect x="{x + 10}" y="{yy}" width="130" height="21" rx="5" fill="{c}" opacity=".14"/>')
            o.append(text(lab, x + 75, yy + 14.5, 10.5, t["text"], "mono500", "middle"))
    elif kind == "medallion":
        cols = [("raw", t["faint"]), ("staging", t["muted"]), ("warehouse", t["blue"]), ("analytics", t["gold"])]
        for i, (lab, cc) in enumerate(cols):
            yy = y + i * 29
            w = 150 - i * 0
            o.append(f'<rect x="{x}" y="{yy}" width="{w}" height="22" rx="6" fill="{cc}" opacity=".18"/>'
                     f'<rect x="{x}" y="{yy}" width="4" height="22" rx="2" fill="{cc}"/>')
            o.append(text(lab, x + 14, yy + 15, 10.5, t["text"], "mono500"))
    return "".join(o)


def project_card(slug, mode):
    p, t = PROJECTS[slug], TOKENS[mode]
    c = t[ACCENT[p["acc"]]]
    H = 182
    b = [card(.5, .5, W - 1, H - 1, t, r=16), f'<rect x="0" y="22" width="4" height="{H - 44}" rx="2" fill="{c}"/>']
    b.append(text(p["cat"], 28, 40, 11, c, "mono600", ls=1.6))
    sw = tw(p["status"], 10, "mono600", 1.1) + 22
    sx = 28 + tw(p["cat"], 11, "mono600", 1.6) + 14
    b.append(f'<rect x="{_num(sx)}" y="27" width="{_num(sw)}" height="19" rx="9.5" fill="{c}" opacity="{t["tint"] + .04}"/>')
    b.append(f'<circle cx="{_num(sx + 9)}" cy="36.5" r="2.6" fill="{c}"/>')
    b.append(text(p["status"], sx + 15, 40.2, 10, c, "mono600", ls=1.1))
    b.append(text(p["title"], 28, 76, 26, t["text"], "inter700", ls=-0.4))
    b.append(text(p["line"], 28, 102, 14, t["muted"], "inter400"))
    fx = 28
    for f in p["facts"]:
        fw = tw(f, 11.5, "inter500") + 18
        b.append(f'<rect x="{_num(fx)}" y="116" width="{_num(fw)}" height="22" rx="6" fill="{t["raised"]}" stroke="{t["border"]}"/>')
        b.append(text(f, fx + 9, 131, 11.5, t["text"], "inter500"))
        fx += fw + 8
    lx = 28
    for key, lab in p["logos"]:
        b.append(logo(key, lx, 152, 16, t, t["surface"]))
        b.append(text(lab, lx + 21, 164.5, 11.5, t["muted"], "inter500"))
        lx += 21 + tw(lab, 11.5, "inter500") + 16
    b.append(motif(p["motif"], W - 182, 38, t, c))
    return svg(W, H, "".join(b), f'{p["title"]} ({p["status"].title()})',
               f'{p["cat"].title()}. {p["line"]} Highlights: {", ".join(p["facts"])}. Stack: {", ".join(l for _, l in p["logos"])}.')


# --------------------------------------------------------------------------- 5. animated data pipeline (concept A)
def pipeline(mode):
    t = TOKENS[mode]
    H = 400
    b = [card(.5, .5, W - 1, H - 1, t, r=18, fill=t["page"])]
    b.append(text("REFERENCE ARCHITECTURE", 32, 42, 11, t["teal"], "mono600", ls=1.8))
    b.append(text("Batch data pipeline · medallion pattern", 32, 70, 21, t["text"], "inter700", ls=-0.2))
    b.append(text("The pattern behind my warehouse and lakehouse projects. Conceptual, not a production system.", 32, 94, 13, t["muted"]))
    stages = [("Sources", "CSV · JSON · APIs · OLTP", "faint", "src"), ("Ingest", "Python · incremental", "teal", "py"),
              ("Bronze", "raw, append-only", "gold", "b"), ("Silver", "typed, deduplicated", "muted", "s"),
              ("Gold", "facts & dimensions", "gold", "g")]
    bw, gap, y0 = 148, 23, 130
    x0 = (W - (5 * bw + 4 * gap)) / 2
    centers = []
    tier_col = {"Bronze": "#B87333", "Silver": "#9AA7B8" if mode == "dark" else "#6E7B8C", "Gold": t["gold"]}
    for i, (name, sub, ck, _) in enumerate(stages):
        x = x0 + i * (bw + gap)
        c = tier_col.get(name, t[ck] if ck not in ("faint", "muted") else t["muted"])
        if name == "Ingest":
            c = t["teal"]
        if name == "Sources":
            c = t["blue"]
        b.append(card(x, y0, bw, 92, t, r=12))
        b.append(f'<rect x="{_num(x)}" y="{y0}" width="{bw}" height="4" rx="2" fill="{c}"/>')
        b.append(text(name, x + bw / 2, y0 + 40, 17, t["text"], "inter700", "middle"))
        for j, ln in enumerate(wrap(sub, 11.5, "inter400", bw - 16)):
            b.append(text(ln, x + bw / 2, y0 + 62 + j * 16, 11.5, t["muted"], "inter400", "middle"))
        centers.append((x, x + bw))
    # connectors + packets
    cy = y0 + 46
    for i in range(4):
        xa, xb = centers[i][1], centers[i + 1][0]
        d = f"M{_num(xa)} {cy}H{_num(xb)}"
        b.append(f'<path d="{d}" stroke="{t["line"]}" stroke-width="2"/>'
                 f'<path d="M{_num(xb - 6)} {cy - 4}l6 4-6 4" fill="none" stroke="{t["line"]}" stroke-width="2"/>')
    pk = [t["blue"], t["teal"], t["gold"], t["violet"]]
    for i in range(4):
        seg = f"M{_num(centers[i][1] + 2)} {cy}H{_num(centers[i + 1][0] - 8)}"
        for lap in range(2):
            b.append(f'<rect class="pkt" x="-3.5" y="-3.5" width="7" height="7" rx="1.5" fill="{pk[i]}" opacity="0">'
                     f'<animateMotion dur="6s" begin="{i * 0.9 + lap * 3:.1f}s" repeatCount="indefinite" path="{seg}" keyPoints="0;1;1" keyTimes="0;.16;1" calcMode="linear"/>'
                     f'<animate attributeName="opacity" dur="6s" begin="{i * 0.9 + lap * 3:.1f}s" repeatCount="indefinite" values="0;1;1;0;0" keyTimes="0;.03;.13;.17;1"/></rect>')
    # quality gate bar
    gy = y0 + 112
    gx0, gx1 = centers[1][0], centers[4][1]
    b.append(f'<rect x="{_num(gx0)}" y="{gy}" width="{_num(gx1 - gx0)}" height="30" rx="8" fill="{t["emerald"]}" opacity="{t["tint"]}"/>')
    b.append(f'<rect x="{_num(gx0)}" y="{gy}" width="{_num(gx1 - gx0)}" height="30" rx="8" fill="none" stroke="{t["emerald"]}" stroke-opacity=".45"/>')
    b.append(text("DATA QUALITY GATES   schema · nulls · duplicates · referential integrity · freshness", (gx0 + gx1) / 2, gy + 19.5, 10.5, t["emerald"], "mono600", "middle", ls=0.4))
    # serve layer
    sy = gy + 58
    gold_mid = (centers[4][0] + centers[4][1]) / 2
    b.append(f'<path d="M{_num(gold_mid)} {y0 + 92}V{gy}M{_num(gold_mid)} {gy + 30}V{sy - 14}H{W / 2}V{sy}" fill="none" stroke="{t["line"]}" stroke-width="2"/>')
    serve = [("powerbi", "BI dashboards", "Power BI · DAX"), ("sql", "SQL analytics", "KPIs · ad-hoc queries"), ("rest", "Data products", "APIs · exports")]
    sw, sgap = 220, 20
    sx0 = (W - (3 * sw + 2 * sgap)) / 2
    b.append(f'<path d="M{_num(sx0 + sw / 2)} {sy}H{_num(sx0 + 2.5 * sw + 2 * sgap)}" stroke="{t["line"]}" stroke-width="2"/>')
    for i, (ic, a, s2) in enumerate(serve):
        x = sx0 + i * (sw + sgap)
        b.append(f'<path d="M{_num(x + sw / 2)} {sy}V{sy + 12}" stroke="{t["line"]}" stroke-width="2"/>')
        b.append(card(x, sy + 12, sw, 58, t, r=12))
        b.append(logo(ic, x + 16, sy + 29, 22, t, t["surface"]))
        b.append(text(a, x + 50, sy + 38, 14, t["text"], "inter600"))
        b.append(text(s2, x + 50, sy + 56, 11.5, t["muted"]))
    style = REDUCED
    return svg(W, H, "".join(b), "Reference batch data pipeline using the medallion pattern",
               "Sources (CSV, JSON, APIs, OLTP) are ingested incrementally with Python into Bronze (raw), Silver (typed, deduplicated) and Gold (facts and dimensions) layers, guarded by data quality checks, and served to BI dashboards, SQL analytics and data products. Conceptual diagram.", style)


# --------------------------------------------------------------------------- 6. software architecture (TaskFlow, as implemented)
def architecture(mode):
    t = TOKENS[mode]
    H = 360
    b = [card(.5, .5, W - 1, H - 1, t, r=18, fill=t["page"])]
    b.append(text("AS IMPLEMENTED · TASKFLOW NEXUS", 32, 42, 11, t["teal"], "mono600", ls=1.8))
    b.append(text("Layered web application architecture", 32, 70, 21, t["text"], "inter700", ls=-0.2))
    b.append(text("Request path from the React dashboard through FastAPI to a relational store.", 32, 94, 13, t["muted"]))
    cols = [
        ("Client", "blue", [("react", "React 19 + Vite"), ("typescript", "TypeScript"), ("tailwind", "Tailwind CSS")], "Axios API client"),
        ("API", "teal", [("fastapi", "FastAPI routers"), ("rest", "users · projects · tasks"), ("python", "CORS, status codes")], "17 REST endpoints"),
        ("Domain", "violet", [("pydantic", "Pydantic schemas"), ("python", "CRUD service layer"), ("rest", "validation, filters")], "soft delete, filtering"),
        ("Data", "gold", [("sqlalchemy", "SQLAlchemy 2 ORM"), ("postgresql", "SQLite or PostgreSQL"), ("sql", "Alembic migrations")], "users > projects > tasks"),
    ]
    cw, gap, y0 = 186, 18, 124
    x0 = (W - (4 * cw + 3 * gap)) / 2
    for i, (name, acc, rows, foot) in enumerate(cols):
        x = x0 + i * (cw + gap)
        c = t[acc]
        b.append(card(x, y0, cw, 196, t, r=14))
        b.append(f'<rect x="{_num(x)}" y="{y0}" width="{cw}" height="4" rx="2" fill="{c}"/>')
        b.append(text(name.upper(), x + 16, y0 + 32, 11, c, "mono600", ls=1.6))
        for j, (ic, lab) in enumerate(rows):
            yy = y0 + 50 + j * 36
            b.append(f'<rect x="{_num(x + 12)}" y="{yy}" width="{cw - 24}" height="28" rx="7" fill="{t["raised"]}" stroke="{t["border"]}"/>')
            b.append(logo(ic, x + 20, yy + 6, 16, t, t["raised"]))
            b.append(text(lab, x + 44, yy + 18.5, 11.5, t["text"], "inter500"))
        b.append(text(foot, x + cw / 2, y0 + 180, 11, t["muted"], "mono500", "middle"))
        if i < 3:
            xa, xb = x + cw, x + cw + gap
            b.append(f'<path d="M{_num(xa + 2)} {y0 + 90}H{_num(xb - 2)}M{_num(xb - 7)} {y0 + 86}l5 4-5 4" fill="none" stroke="{t["line"]}" stroke-width="2"/>'
                     f'<path d="M{_num(xb - 2)} {y0 + 118}H{_num(xa + 2)}M{_num(xa + 7)} {y0 + 114}l-5 4 5 4" fill="none" stroke="{t["line"]}" stroke-width="2" stroke-dasharray="3 3"/>')
    req = f"M{_num(x0 + cw)} {y0 + 90}H{_num(x0 + 3 * (cw + gap))}"
    res = f"M{_num(x0 + 3 * (cw + gap))} {y0 + 118}H{_num(x0 + cw)}"
    b.append(f'<circle class="pkt" r="3.5" fill="{t["blue"]}"><animateMotion dur="5s" repeatCount="indefinite" path="{req}" keyPoints="0;1;1" keyTimes="0;.5;1"/></circle>')
    b.append(f'<circle class="pkt" r="3.5" fill="{t["gold"]}"><animateMotion dur="5s" repeatCount="indefinite" path="{res}" keyPoints="0;0;1" keyTimes="0;.5;1"/></circle>')
    lx = W - 32 - tw("request    response", 10.5, "mono500") - 44
    b.append(f'<path d="M{_num(lx)} 66h16" stroke="{t["line"]}" stroke-width="2"/>' + text("request", lx + 22, 70, 10.5, t["muted"], "mono500"))
    lx2 = lx + 22 + tw("request", 10.5, "mono500") + 18
    b.append(f'<path d="M{_num(lx2)} 66h16" stroke="{t["line"]}" stroke-width="2" stroke-dasharray="3 3"/>' + text("response", lx2 + 22, 70, 10.5, t["muted"], "mono500"))
    b.append(text("Tested in CI on SQLite and PostgreSQL 17, with a Docker Compose smoke test. Next milestone: authentication.", 32, H - 24, 12, t["muted"]))
    return svg(W, H, "".join(b), "TaskFlow Nexus architecture as implemented",
               "React 19, Vite, TypeScript and Tailwind client calls a FastAPI API with users, projects and tasks routers (17 REST endpoints), which uses Pydantic schemas and a CRUD service layer over SQLAlchemy 2 on SQLite or PostgreSQL, with Alembic migrations. Tested in CI on SQLite and PostgreSQL 17, with a Docker Compose smoke test; authentication is the next milestone.", REDUCED)


# --------------------------------------------------------------------------- 7. divider
def divider(mode):
    t = TOKENS[mode]
    H = 24
    b = [f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{t["blue"]}" stop-opacity="0"/>'
         f'<stop offset=".3" stop-color="{t["blue"]}"/><stop offset=".5" stop-color="{t["teal"]}"/><stop offset=".7" stop-color="{t["violet"]}"/>'
         f'<stop offset="1" stop-color="{t["violet"]}" stop-opacity="0"/></linearGradient></defs>',
         f'<rect x="0" y="11.5" width="{W}" height="1" fill="url(#g)" opacity=".7"/>']
    for i, k in enumerate(("blue", "teal", "violet")):
        b.append(f'<circle cx="{W / 2 - 14 + i * 14}" cy="12" r="3" fill="{t[k]}"/>')
    return svg(W, H, "".join(b), "Section divider", "Decorative divider")


# --------------------------------------------------------------------------- build
def main():
    jobs = {
        "hero/hero": hero, "sections/engineering-focus": focus, "sections/technology-ecosystem": stack,
        "diagrams/data-pipeline-animated": pipeline, "diagrams/taskflow-architecture": architecture,
        "sections/divider": divider,
    }
    jobs["sections/engineering-focus-mobile"] = lambda m: focus(m, 440)
    jobs["sections/technology-ecosystem-mobile"] = lambda m: stack(m, 440)
    for slug in PROJECTS:
        jobs[f"projects/{slug}"] = (lambda s: (lambda m: project_card(s, m)))(slug)
    report = []
    for name, fn in jobs.items():
        for mode in ("dark", "light"):
            out = OUT / f"{name}-{mode}.svg"
            out.parent.mkdir(parents=True, exist_ok=True)
            data = fn(mode)
            out.write_text(data)
            report.append((out.relative_to(OUT), len(data.encode())))
    for p, n in report:
        print(f"{n / 1024:7.1f} KB  {p}")
    print(f"total {sum(n for _, n in report) / 1024:.1f} KB")


if __name__ == "__main__":
    main()
