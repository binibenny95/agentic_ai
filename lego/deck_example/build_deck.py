"""BACKUP of the presented deck: a 1:1 copy of lego/archive/build_deck.py (11 slides).

Keep the two scripts in sync: copy lego/archive/build_deck.py here and change only OUT.

Run:  python lego/deck_example/build_deck.py
Output: lego/deck_example/Agent-Execution-Gateway-example.pptx
"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).parent
OUT = HERE / "Agent-Execution-Gateway-example.pptx"  # backup: a 1:1 copy of lego/Agent-Execution-Gateway-reviewed.pptx
ARCH_PNG = HERE / "architecture-network.png"

# ---------- palette ----------
NAVY = RGBColor(0x1B, 0x2A, 0x41)
NAVY_2 = RGBColor(0x2C, 0x3E, 0x5C)
INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x64, 0x74, 0x8B)
LIGHT = RGBColor(0xFF, 0xFF, 0xFF)      # cards are white with a soft shadow, on the BG colour
BG = RGBColor(0xF3, 0xF6, 0xFA)         # content-slide background: cool light grey
AMBER_DARK = RGBColor(0xB4, 0x53, 0x09)  # amber that is readable on a light background
SHADOW = "1B2A41"
LINE = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
AMBER = RGBColor(0xF2, 0xB7, 0x05)
AMBER_SOFT = RGBColor(0xFE, 0xF3, 0xC7)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_SOFT = RGBColor(0xD5, 0xF5, 0xEF)
RED = RGBColor(0xDC, 0x26, 0x26)
RED_SOFT = RGBColor(0xFE, 0xE2, 0xE2)
BLUE_SOFT = RGBColor(0xE0, 0xEC, 0xFF)
GREEN_SOFT = RGBColor(0xDC, 0xFC, 0xE7)

FONT = "Calibri"
MONO = "Courier New"
TOTAL = 11

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
TITLE_ONLY = prs.slide_layouts[5]


# ---------- helpers ----------
def _apply_font(run, size, bold, color, italic, font):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.name = font
    f.color.rgb = color


def _bullet(p, color):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(Inches(0.22)))
    pPr.set("indent", str(-Inches(0.2)))
    buClr = pPr.makeelement(qn("a:buClr"), {})
    clr = buClr.makeelement(qn("a:srgbClr"), {"val": str(color)})
    buClr.append(clr)
    pPr.append(buClr)
    pPr.append(pPr.makeelement(qn("a:buChar"), {"char": "•"}))


def text(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, margin=0.0, name=None):
    """paras: list of dicts: t (str or list of (str, opts)), size, bold, color,
    italic, font, align, bullet, after."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    for i, spec in enumerate(paras):
        if isinstance(spec, str):
            spec = {"t": spec}
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = spec.get("align", PP_ALIGN.LEFT)
        if spec.get("after") is not None:
            p.space_after = Pt(spec["after"])
        if spec.get("bullet"):
            _bullet(p, spec.get("bullet_color", MUTED))
        runs = spec["t"] if isinstance(spec["t"], list) else [(spec["t"], {})]
        for rt, ro in runs:
            r = p.add_run()
            r.text = rt
            _apply_font(
                r,
                ro.get("size", spec.get("size", 14)),
                ro.get("bold", spec.get("bold", False)),
                ro.get("color", spec.get("color", INK)),
                ro.get("italic", spec.get("italic", False)),
                ro.get("font", spec.get("font", FONT)),
            )
    return box


def _soft_shadow(shape):
    """A subtle drop shadow, so cards lift off the background."""
    spPr = shape._element.spPr
    eff = spPr.find(qn("a:effectLst"))
    if eff is None:
        eff = spPr.makeelement(qn("a:effectLst"), {})
        spPr.append(eff)
    sh = eff.makeelement(qn("a:outerShdw"), {"blurRad": "88900", "dist": "19050", "dir": "5400000",
                                             "algn": "t", "rotWithShape": "0"})
    clr = sh.makeelement(qn("a:srgbClr"), {"val": SHADOW})
    clr.append(clr.makeelement(qn("a:alpha"), {"val": "16000"}))
    sh.append(clr)
    eff.append(sh)


def box(slide, x, y, w, h, fill, line=None, rounded=True, shape=None, line_w=1.0, name=None, shadow=True):
    kind = shape or (MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE)
    s = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        s.name = name
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = min(0.12, 0.12 * 1.2 / max(min(w, h), 0.3))
    s.shadow.inherit = False
    if shadow and fill is not None:
        _soft_shadow(s)
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(line_w)
    return s


def label_box(slide, x, y, w, h, fill, paras, line=None, anchor=MSO_ANCHOR.MIDDLE,
              margin=0.12, shape=None, line_w=1.0):
    box(slide, x, y, w, h, fill, line=line, shape=shape, line_w=line_w)
    return text(slide, x, y, w, h, paras, anchor=anchor, margin=margin)


def badge(slide, x, y, d, label, fill=AMBER, color=NAVY, size=14):
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    c.shadow.inherit = False
    c.fill.solid()
    c.fill.fore_color.rgb = fill
    c.line.fill.background()
    tf = c.text_frame
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", 0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    _apply_font(r, size, True, color, False, FONT)
    return c


def arrow(slide, x1, y1, x2, y2, color=MUTED, width=1.75):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    return c


# Section label shown above each title, so the audience always knows where they are.
KICKERS = {2: "THE PROBLEM", 3: "FRAMING", 4: "DESIGN · ARCHITECTURE", 5: "DESIGN · WHAT I BUILT",
           6: "DESIGN · TRUST BOUNDARIES", 7: "DESIGN · RUNTIME", 8: "DEEP DIVE 1", 9: "DEEP DIVE 2",
           10: "WRAP-UP", 11: "BEHIND THE SCENES"}


def _dot(slide, cx, cy, d, fill):
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - d / 2), Inches(cy - d / 2), Inches(d), Inches(d))
    c.shadow.inherit = False
    c.fill.solid()
    c.fill.fore_color.rgb = fill
    c.line.fill.background()


def new_slide(n, title, subtitle=None, dark=False):
    s = prs.slides.add_slide(TITLE_ONLY)
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = NAVY if dark else BG
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.6), Inches(0.5), Inches(12.1), Inches(0.7)
    tf = t.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", 0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = title
    _apply_font(r, 34, True, WHITE if dark else NAVY, False, FONT)
    if n in KICKERS:
        k = text(s, 0.6, 0.24, 8, 0.28, [{"t": f"{n:02d}  ·  {KICKERS[n]}", "size": 11, "bold": True, "color": AMBER if dark else AMBER_DARK}])
        k.text_frame.paragraphs[0].runs[0]._r.get_or_add_rPr().set("spc", "60")   # letter spacing
    if subtitle:
        text(s, 0.6, 1.12, 12.1, 0.42, [{"t": subtitle, "size": 17, "italic": True, "color": MUTED}])
    if n > 1:
        # footer: deck name left, progress dots right (the current slide is the big amber one)
        text(s, 0.6, 7.05, 6, 0.28, [{"t": "Agent Execution Gateway  ·  v1 design", "size": 10, "color": MUTED}])
        for i in range(1, TOTAL + 1):
            cur = i == n
            _dot(s, 10.95 + (i - 1) * 0.19, 7.19, 0.13 if cur else 0.08, AMBER if cur else LINE)
        text(s, 9.9, 7.05, 0.85, 0.28, [{"t": f"{n} / {TOTAL}", "size": 10, "bold": True, "color": MUTED,
                                         "align": PP_ALIGN.RIGHT}])
    return s


def notes(slide, body):
    slide.notes_slide.notes_text_frame.text = body


def section_head(slide, x, y, w, label, color=NAVY, size=18):
    text(slide, x, y, w, 0.4, [{"t": label, "size": size, "bold": True, "color": color}])


# =====================================================================
# 1. Title
# =====================================================================
s = new_slide(1, "Enterprise Agent Execution Gateway", dark=True)
s.shapes.title.top = Inches(2.35)
s.shapes.title.width = Inches(8.2)
s.shapes.title.height = Inches(1.5)
s.shapes.title.text_frame.paragraphs[0].runs[0].font.size = Pt(44)
text(s, 0.6, 1.85, 8, 0.4, [{"t": "CASE PRESENTATION  ·  AI ENGINEER, AGENTIC AI FOUNDATION",
                             "size": 13, "bold": True, "color": AMBER}])
text(s, 0.6, 3.95, 8, 0.5, [{"t": "A small, safe first version", "size": 24, "color": LINE}])
for i, (num, lbl) in enumerate([("1", "Deep dive: Human approval"), ("2", "Deep dive: Cost controls")]):
    y = 4.85 + i * 0.7
    box(s, 0.6, y, 6.6, 0.55, NAVY_2)
    badge(s, 0.72, y + 0.09, 0.37, num, size=13)
    text(s, 1.25, y, 5.9, 0.55, [{"t": lbl, "size": 15, "color": WHITE}], anchor=MSO_ANCHOR.MIDDLE)
# a large, soft circle behind the diagram gives the dark title slide some depth
glow = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(8.05), Inches(0.55), Inches(6.4), Inches(6.4))
glow.shadow.inherit = False
glow.fill.solid()
glow.fill.fore_color.rgb = RGBColor(0x23, 0x35, 0x52)
glow.line.fill.background()
# tech motif: agents -> gateway components (with their tech) -> models + enterprise tools
GX, GW = 9.0, 3.9                       # diagram column: x 9.0 .. 12.9
for i, name in enumerate(["triage-agent", "support-agent", "docs-agent"]):
    x = GX + i * 1.32
    label_box(s, x, 1.3, 1.22, 0.45, NAVY_2, [{"t": name, "size": 10, "font": MONO, "color": WHITE,
                                                "align": PP_ALIGN.CENTER}], line=LINE, line_w=0.75, margin=0.04)
    arrow(s, x + 0.61, 1.75, x + 0.61, 2.18, color=LINE, width=1.25)
box(s, GX, 2.2, GW, 2.95, NAVY_2, line=AMBER, line_w=1.75)
text(s, GX + 0.18, 2.27, GW - 0.3, 0.35, [{"t": "Agent Execution Gateway", "size": 13, "bold": True, "color": AMBER}])
text(s, GX + 0.18, 2.27, GW - 0.33, 0.35, [{"t": "POST /runs", "size": 10, "font": MONO, "color": LINE,
                                            "align": PP_ALIGN.RIGHT}], anchor=MSO_ANCHOR.MIDDLE)
comps = [("API", "FastAPI"), ("Run engine", "PostgreSQL"), ("Model router", "approved only"), ("Tool runner", "as the user")]
for i, (name, tech) in enumerate(comps):
    y = 2.68 + i * 0.52
    box(s, GX + 0.15, y, GW - 0.3, 0.44, NAVY)
    text(s, GX + 0.3, y, 1.6, 0.44, [{"t": name, "size": 12, "bold": True, "color": WHITE}], anchor=MSO_ANCHOR.MIDDLE)
    text(s, GX + 1.9, y, GW - 2.15, 0.44, [{"t": tech, "size": 11, "font": MONO, "color": LINE, "align": PP_ALIGN.RIGHT}],
         anchor=MSO_ANCHOR.MIDDLE)
text(s, GX + 0.18, 4.76, GW - 0.3, 0.3, [{"t": "audit + cost log · metadata only", "size": 10, "color": LINE}])
for j, (h, d) in enumerate([("Models", "Claude · Azure OpenAI"), ("Enterprise tools", "Docs · Issues · Git")]):
    x = GX + j * 2.0
    arrow(s, x + 0.95, 5.15, x + 0.95, 5.5, color=LINE, width=1.25)
    label_box(s, x, 5.5, 1.9, 1.0, NAVY_2, [{"t": h, "size": 12, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER},
                                            {"t": d, "size": 10, "color": LINE, "align": PP_ALIGN.CENTER}],
              line=LINE, line_w=0.75, margin=0.06)
notes(s, "Key line: A small, safe v1, with deep dives on human approval and cost controls.\n\n"
         "Opening: Before designing, I made a few assumptions. Please correct me if any are wrong, "
         "because they change the design.")

# =====================================================================
# 2. Problem
# =====================================================================
s = new_slide(2, "The problem", "Every team rebuilds the same risky parts. Solve them once.")
AGENTS = ["triage-agent", "support-agent", "docs-agent"]
# left: today, every agent has its own stack (rows: model, login, approval, logs)
box(s, 0.6, 1.8, 5.95, 3.55, LIGHT)
section_head(s, 0.85, 1.9, 5.5, "Today: every team builds its own", size=16)
stacks = [["anthropic SDK", "openai SDK", "LangChain"],
          ["my gh login", "admin token", "service acct"],
          ["y/N prompt", "none", "Slack message"],
          ["print()", "full prompts", "none"]]
for c, name in enumerate(AGENTS):
    x = 1.7 + c * 1.6
    label_box(s, x, 2.35, 1.5, 0.4, NAVY, [{"t": name, "size": 10, "font": MONO, "color": WHITE, "align": PP_ALIGN.CENTER}],
              margin=0.03)
for r, row_name in enumerate(["model", "login", "approval", "logs"]):
    y = 2.88 + r * 0.48
    text(s, 0.75, y, 0.88, 0.4, [{"t": row_name, "size": 10, "color": MUTED, "align": PP_ALIGN.RIGHT}], anchor=MSO_ANCHOR.MIDDLE)
    for c in range(3):
        v = stacks[r][c]
        risky = v in ("none", "admin token", "full prompts", "my gh login")
        label_box(s, 1.7 + c * 1.6, y, 1.5, 0.4, RED_SOFT if risky else WHITE,
                  [{"t": v, "size": 10, "font": MONO, "color": RED if risky else INK, "align": PP_ALIGN.CENTER}],
                  line=None if risky else LINE, line_w=0.75, margin=0.03)
text(s, 0.85, 4.85, 5.5, 0.35, [{"t": "Three agents, three different sets of rules", "size": 13, "italic": True, "color": MUTED}])

# right: with the gateway, teams bring only prompt + tools
box(s, 6.78, 1.8, 5.95, 3.55, LIGHT)
section_head(s, 7.03, 1.9, 5.5, "With the gateway: built once", size=16)
for c, name in enumerate(AGENTS):
    x = 7.03 + c * 1.88
    label_box(s, x, 2.35, 1.75, 0.4, NAVY, [{"t": name, "size": 10, "font": MONO, "color": WHITE, "align": PP_ALIGN.CENTER}],
              margin=0.03)
    text(s, x, 2.77, 1.75, 0.25, [{"t": "prompt · tools", "size": 10, "color": MUTED, "align": PP_ALIGN.CENTER}])
    arrow(s, x + 0.875, 3.02, x + 0.875, 3.18)
box(s, 7.03, 3.18, 5.5, 1.48, NAVY_2, line=AMBER, line_w=1.5)
text(s, 7.2, 3.21, 5.2, 0.3, [{"t": "Agent Execution Gateway", "size": 12, "bold": True, "color": AMBER}])
cells = [("API", "FastAPI"), ("Run engine", "PostgreSQL"), ("Model router", "approved only"), ("Tool runner", "as the user")]
for k, (name, tech) in enumerate(cells):
    row, col = divmod(k, 2)
    cx, cy = 7.15 + col * 2.67, 3.55 + row * 0.53
    box(s, cx, cy, 2.58, 0.45, NAVY)
    text(s, cx + 0.1, cy, 2.4, 0.45, [{"t": [(name, {"bold": True, "color": WHITE}), ("  " + tech, {"font": MONO, "color": LINE, "size": 9})],
                                       "size": 11}], anchor=MSO_ANCHOR.MIDDLE)
arrow(s, 9.78, 4.66, 9.78, 4.85)
label_box(s, 7.03, 4.85, 5.5, 0.38, WHITE, [{"t": "Models + enterprise tools", "size": 12, "align": PP_ALIGN.CENTER}],
          line=LINE, margin=0.03)
for i, h in enumerate(["The same work, done many times", "Different security rules per team", "Nobody sees the full picture"]):
    x = 0.6 + i * 4.1
    box(s, x, 5.65, 3.9, 1.1, RED_SOFT)
    badge(s, x + 0.2, 5.99, 0.42, "!", fill=RED, color=WHITE, size=16)
    text(s, x + 0.8, 5.65, 3.0, 1.1, [{"t": h, "size": 15, "bold": True}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: Every team rebuilds the same risky parts. Solve them once.\n\n"
         "- Walk the left table row by row: three agents, three model SDKs, three ways to log in (one is my personal gh "
         "login, one a shared admin token), three ideas of approval (one has none), three kinds of logging (one copies full "
         "prompts, one has none). The red cells are the risks.\n"
         "- Right side: each team brings only its prompt and tools. Login, approval, model choice and logging are done once.\n"
         "- Today each team builds model access, tool connectors, logins, retries and monitoring itself.\n"
         "- That gives duplication, inconsistent controls and operational risk.\n"
         "- The gateway does the common, risky parts once; teams focus on what their agent does.")

# =====================================================================
# 3. Assumptions + risks + requirements
# =====================================================================
s = new_slide(3, "Assumptions, requirements and risks", "Five assumptions keep v1 small. The design is built around three risks.")
section_head(s, 0.6, 1.62, 6.8, "Assumptions")
assum = [("Login already exists", "Company SSO gives us the employee's token."),
         ("Tools check permissions", "They accept the employee's token."),
         ("Small start", "One pilot team, a few thousand runs a day."),
         ("Every write needs approval", "The only write tool in v1: create issue."),
         ("Teams own the brain, the gateway the hands", "Team: prompt + tools. Gateway: loop + every call.")]
for i, (h, d) in enumerate(assum):
    y = 2.02 + i * 0.75
    box(s, 0.6, y, 6.8, 0.67, LIGHT)
    badge(s, 0.78, y + 0.13, 0.41, str(i + 1), size=12)
    text(s, 1.38, y, 5.9, 0.67, [{"t": h, "size": 14, "bold": True}, {"t": d, "size": 12}], anchor=MSO_ANCHOR.MIDDLE)
section_head(s, 7.8, 1.62, 4.9, "Top 3 risks", color=RED)
risks = [("Permission leak", "The employee's token on every tool call"),
         ("Duplicate write", "Approval + a write key"),
         ("Secrets in logs", "Logs hold metadata only")]
for i, (h, d) in enumerate(risks):
    y = 2.02 + i * 1.03
    box(s, 7.8, y, 4.9, 0.92, RED_SOFT)
    text(s, 8.0, y, 4.6, 0.92, [{"t": h, "size": 15, "bold": True, "color": RED, "after": 1},
                                {"t": [("Defence: ", {"bold": True, "color": TEAL}), (d, {})], "size": 13}],
         anchor=MSO_ANCHOR.MIDDLE)
text(s, 7.8, 5.12, 4.9, 0.55, [{"t": [("Not in v1: ", {"bold": True}), ("code changes · runs with no user · multiple agents", {})],
                                "size": 12, "color": MUTED}], anchor=MSO_ANCHOR.MIDDLE)
# the most important requirements, as one strip
box(s, 0.6, 5.92, 12.1, 0.88, NAVY)
text(s, 0.8, 5.92, 1.4, 0.88, [{"t": "Must do", "size": 15, "bold": True, "color": AMBER}], anchor=MSO_ANCHOR.MIDDLE)
reqs = ["Act as the employee", "Approved models only", "Pause, resume later", "Never write twice", "Record who, what, cost"]
for i, r in enumerate(reqs):
    x = 2.15 + i * 2.1
    label_box(s, x, 6.07, 1.98, 0.58, NAVY_2, [{"t": r, "size": 12, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}],
              margin=0.04)
notes(s, "Key line: Five assumptions keep v1 small. The design is built around three risks.\n\n"
         "Say when you show the slide: \"Please correct me if any of these is wrong, because it changes the design.\"\n\n"
         "Must do (the most important requirements): call tools as the employee; use only approved, active models; pause before "
         "writes and resume hours later on the same versions; never repeat a write, even after a timeout; record who, what, "
         "which model and rules, approval and cost, without copying content into logs.\n"
         "Also (if asked): start a run for a logged-in employee; let teams register agents and tools.\n"
         "Targets: never exceed the employee's permissions; zero duplicate writes; survives restarts and waits hours; "
         "metadata-only logs; cost visible per team and agent; ~99.5% business hours.\n"
         "If an assumption is wrong: tools can't take a user token -> the gateway needs its own permission check for that tool. "
         "Much higher load -> add a queue and more workers. Code changes needed in v1 -> a second write tool with the same rules.")

# =====================================================================
# 4. Architecture
# =====================================================================
s = new_slide(4, "Architecture", "The gateway runs the loop and makes every call. Teams never hold user tokens.")
box(s, 0.35, 1.58, 8.85, 5.3, WHITE)              # a white card behind the diagram
pic = s.shapes.add_picture(str(ARCH_PNG), Inches(0.45), Inches(1.65), width=Inches(8.65))
pic.crop_top = 0.07
pic.height = Inches(8.65 * 1660 / 2580 * 0.93)
cards = [("The gateway runs the loop", "Teams register an agent definition."),
         ("Every call goes through it", "One set of rules for every team."),
         ("Red numbers", "Where we check: next slide.")]
for i, (h, d) in enumerate(cards):
    y = 1.85 + i * 1.62
    box(s, 9.4, y, 3.3, 1.42, LIGHT)
    text(s, 9.6, y, 3.0, 1.42, [{"t": h, "size": 16, "bold": True, "color": NAVY, "after": 3}, {"t": d, "size": 14}],
         anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: The gateway runs the loop and makes every call. Teams never hold user tokens.\n\n"
         "Components: API (login check, start runs, approvals) · Run engine (the loop, saves every step) · "
         "Model router (approved models, one API for all providers) · Tool runner (rules, employee's token, no repeated writes) · "
         "Audit and cost log (metadata only). Stores: Run store, Registry (agents, tools).\n"
         "Why the gateway runs the loop: all state is in one place, so pause and resume is 'load and continue'. "
         "Trade-off: teams get less freedom than custom code.")

# =====================================================================
# 5. What I built: the demo
# =====================================================================
s = new_slide(5, "What I built: a small working gateway", "Same design, running on my laptop.")
DEMO_PNG = HERE.parent / "04-architecture-demo.png"          # 1400 x 810 diagram, rendered at 2x
# Full width: crop the image's own title (top) and its "not built" row + legend (bottom); the cards below cover those.
CROP_TOP, CROP_BOTTOM, PW = 0.095, 0.352, 12.2
box(s, 0.45, 1.55, 12.4, 4.03, WHITE)             # a white card behind the diagram
pic = s.shapes.add_picture(str(DEMO_PNG), Inches(0.55), Inches(1.62), width=Inches(PW))
pic.crop_top = CROP_TOP
pic.crop_bottom = CROP_BOTTOM
pic.height = Inches(PW * 810 / 1400 * (1 - CROP_TOP - CROP_BOTTOM))
text(s, 0.6, 5.62, 12.1, 0.3, [{"t": [("Blue", {"bold": True, "color": RGBColor(0x1D, 0x4E, 0xD8)}), (" = what the demo uses  ·  ", {}),
                                       ("purple", {"bold": True, "color": RGBColor(0x7C, 0x3A, 0xED)}), (" = production  ·  ", {}),
                                       ("grey dashed", {"bold": True}), (" = not built yet  ·  ", {}),
                                       ("red numbers", {"bold": True, "color": RED}), (" = where we check (next slide)", {})],
                                 "size": 12, "color": MUTED}])
cards = [("Real", TEAL_SOFT, NAVY, "approval + resume · write keys · cost limit", FONT),
         ("Stand-ins", AMBER_SOFT, NAVY, "SQLite · YAML files · fake logins", FONT),
         ("Not built yet", LIGHT, NAVY, "token broker · team budgets", FONT),
         ("Try it", NAVY, AMBER, "python -m gateway.selftest", MONO)]
for i, (h, fill, hc, d, f) in enumerate(cards):
    x = 0.6 + i * 3.05
    box(s, x, 5.95, 2.93, 0.85, fill)
    text(s, x + 0.15, 5.95, 2.7, 0.85, [{"t": h, "size": 13, "bold": True, "color": hc},
                                        {"t": d, "size": 11 if f == FONT else 10, "font": f,
                                         "color": WHITE if fill == NAVY else INK}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: Same design, running on my laptop.\n\n"
         "Say: \"To check the design holds up, I built a small version of it. Same components as the architecture slide, but "
         "small: FastAPI, one worker thread, SQLite, YAML files. It runs a real CI triage agent against GitHub and Claude.\"\n"
         "- Real: the run pauses for approval and resumes from the database; every write gets a key and is never repeated, even "
         "after a timeout or a crash; each run has a cost in euros and stops at its limit.\n"
         "- Stand-ins: SQLite instead of PostgreSQL, YAML files instead of registry tables, fake logins instead of Entra ID.\n"
         "- Not built: the token broker (every GitHub call still uses my own login) and team budgets.\n"
         "- Demo if asked: python -m gateway.selftest runs approval, both timeout cases, crash recovery and the cost limit in "
         "seconds, with a fake model and fake GitHub, no API key needed.")

# =====================================================================
# 6. Who owns what + where we check
# =====================================================================
s = new_slide(6, "Who owns what, and where we check", "Model output is never trusted. It's checked before every tool call.")
# --- the request path: who owns each box (color) and where we check (red numbers) ---
COLS = [0.6, 3.1, 5.6, 8.1, 10.6]
BW, BH = 1.95, 0.85
R1, R2 = 1.85, 3.3                       # row tops


def node(x, y, name, detail, owner):
    """owner: 'team' (amber), 'gateway' (navy), 'outside' (white)."""
    fill, nc, dc, ln = {"team": (AMBER_SOFT, NAVY, INK, None), "gateway": (NAVY, WHITE, LINE, None),
                        "outside": (WHITE, NAVY, MUTED, LINE)}[owner]
    box(s, x, y, BW, BH, fill, line=ln, line_w=1.0)
    text(s, x, y, BW, BH, [{"t": name, "size": 14, "bold": True, "color": nc, "align": PP_ALIGN.CENTER},
                           {"t": detail, "size": 10, "font": MONO, "color": dc, "align": PP_ALIGN.CENTER}],
         anchor=MSO_ANCHOR.MIDDLE, margin=0.05)


node(COLS[0], R1, "Employee", "browser", "outside")
node(COLS[1], R1, "Team app", "chat · approve", "team")
node(COLS[2], R1, "API", "login check", "gateway")
node(COLS[3], R1, "Run engine", "the loop", "gateway")
node(COLS[4], R1, "Model providers", "outside the company", "outside")
node(COLS[1], R2, "Agent definition", "prompt · tools", "team")
node(COLS[2], R2, "Registry", "agents · tools", "gateway")
node(COLS[3], R2, "Tool runner", "rules · approval", "gateway")
node(COLS[4], R2, "Enterprise tools", "docs · issues · git", "outside")
mid1, mid2 = R1 + BH / 2, R2 + BH / 2
for a, b in [(0, 1), (1, 2), (2, 3), (3, 4)]:
    arrow(s, COLS[a] + BW, mid1, COLS[b] - 0.02, mid1)
arrow(s, COLS[1] + BW, mid2, COLS[2] - 0.02, mid2)                       # definition -> registry
arrow(s, COLS[2] + BW, R2 + 0.15, COLS[3] - 0.02, R1 + BH - 0.12)        # registry -> run engine
arrow(s, COLS[3] + BW / 2, R1 + BH, COLS[3] + BW / 2, R2 - 0.02)         # run engine -> tool runner
arrow(s, COLS[3] + BW, mid2, COLS[4] - 0.02, mid2)                       # tool runner -> tools
for num, (bx, by) in enumerate([(COLS[2] - 0.275, mid1), (COLS[3] + BW / 2, (R1 + BH + R2) / 2),
                                (COLS[4] - 0.275, mid1), (COLS[4] - 0.275, mid2)], start=1):
    badge(s, bx - 0.19, by - 0.19, 0.38, str(num), fill=RED, color=WHITE, size=12)

# --- the four checks, one line each ---
checks = [("Is it really them?", "SSO checks the login"),
          ("Is the request allowed?", "tool list · input · approval"),
          ("May this data leave?", "approved models + regions"),
          ("Act as the employee", "their token, their permissions")]
for i, (h, d) in enumerate(checks):
    x = 0.6 + i * 3.06
    box(s, x, 4.5, 2.94, 0.95, LIGHT)
    badge(s, x + 0.15, 4.75, 0.45, str(i + 1), fill=RED, color=WHITE)
    text(s, x + 0.72, 4.5, 2.15, 0.95, [{"t": h, "size": 14, "bold": True}, {"t": d, "size": 12}], anchor=MSO_ANCHOR.MIDDLE)

# --- who owns what ---
box(s, 0.6, 5.7, 5.95, 1.1, AMBER_SOFT)
text(s, 0.85, 5.7, 5.5, 1.1, [{"t": "The product team owns", "size": 15, "bold": True, "color": NAVY},
                              {"t": "the prompt · the tools it needs · its app · answer quality", "size": 13}],
     anchor=MSO_ANCHOR.MIDDLE)
box(s, 6.75, 5.7, 5.95, 1.1, NAVY)
text(s, 7.0, 5.7, 5.5, 1.1, [{"t": "The gateway owns", "size": 15, "bold": True, "color": AMBER},
                             {"t": "every model + tool call · approval · state · audit + cost", "size": 13, "color": WHITE}],
     anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: Model output is never trusted. It's checked before every tool call.\n\n"
         "- Walk the path left to right: the employee uses the team's app; the app calls the gateway's API; the run engine "
         "asks the model and, when the model asks for a tool, hands the request to the tool runner. Amber = the team owns it, "
         "navy = the gateway owns it, white = outside.\n"
         "- The red numbers are where we check: (1) is it really them, (2) is the model's request allowed, (3) may this data "
         "leave the company, (4) act as the employee so the tool enforces their permissions.\n"
         "- Prompt injection example: a document says 'ignore your instructions...'. The gateway still only allows tools in "
         "the agent's definition, checks the input format, and requires approval for writes.\n"
         "- Two identities: the employee's (delegated) for every tool call on user data; the gateway's own (workload) for "
         "model calls, logs and background checks, never for user data.")

# =====================================================================
# 7. One run, end to end (happy path + the write timing out)
# =====================================================================
s = new_slide(7, "One run, end to end", "Save each step before acting. If the write times out: unknown, not failed.")


def line(x1, y1, x2, y2, color=MUTED, width=1.75):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)


# --- the timeline ---
steps = [("Start", "login checked", LIGHT, NAVY, INK),
         ("Read", "tools as the employee", LIGHT, NAVY, INK),
         ("Ask to write", "exact issue saved", LIGHT, NAVY, INK),
         ("Wait", "hours, nothing held", AMBER_SOFT, NAVY, INK),
         ("Approve", "exact action, once", LIGHT, NAVY, INK),
         ("Write", "record first, then call", NAVY, WHITE, LINE)]
SW, SG, SY, SH = 1.75, 0.32, 1.85, 1.1
for i, (h, d, fill, hc, dc) in enumerate(steps):
    x = 0.6 + i * (SW + SG)
    box(s, x, SY, SW, SH, fill)
    badge(s, x + 0.12, SY + 0.12, 0.36, str(i + 1), size=12)
    text(s, x + 0.08, SY + 0.42, SW - 0.16, 0.65, [{"t": h, "size": 16, "bold": True, "color": hc, "align": PP_ALIGN.CENTER},
                                                   {"t": d, "size": 11, "color": dc, "align": PP_ALIGN.CENTER}])
    if i < len(steps) - 1:
        arrow(s, x + SW + 0.02, SY + SH / 2, x + SW + SG - 0.02, SY + SH / 2)

# --- the branch: from "Write" down and back to the left ---
WX = 0.6 + 5 * (SW + SG) + SW / 2          # centre of the Write box
BY = 3.45                                  # the branch line
line(WX, SY + SH, WX, BY)
line(1.9, BY, WX, BY)
arrow(s, 1.9, BY, 1.9, 4.28)
text(s, 3.2, BY - 0.36, 6.0, 0.32, [{"t": "if the write times out", "size": 12, "italic": True, "color": MUTED,
                                     "align": PP_ALIGN.CENTER}])

RY, RH = 4.3, 1.0
label_box(s, 0.6, RY, 2.6, RH, RED_SOFT, [{"t": "Write times out", "size": 15, "bold": True, "color": RED, "align": PP_ALIGN.CENTER},
                                          {"t": "did it happen?", "size": 12, "align": PP_ALIGN.CENTER}])
arrow(s, 3.22, RY + RH / 2, 3.53, RY + RH / 2)
label_box(s, 3.55, RY, 2.6, RH, LIGHT, [{"t": "Mark UNKNOWN", "size": 15, "bold": True, "color": NAVY, "align": PP_ALIGN.CENTER},
                                        {"t": "not failed", "size": 12, "align": PP_ALIGN.CENTER}])
arrow(s, 6.17, RY + RH / 2, 6.48, RY + RH / 2)
label_box(s, 6.5, RY, 3.0, RH, NAVY, [{"t": "Look for the key", "size": 15, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER},
                                      {"t": "run-881-step-3", "size": 13, "bold": True, "font": MONO, "color": AMBER,
                                       "align": PP_ALIGN.CENTER}])
outs = [("Found", "mark DONE, no duplicate", GREEN_SOFT, INK),
        ("Not found", "no blind retry: a person checks", AMBER_SOFT, INK),
        ("Can't check", "tell the person, check again later", RED_SOFT, RED)]
for j, (h, d, fill, hc) in enumerate(outs):
    oy = 3.62 + j * 0.84
    arrow(s, 9.52, RY + RH / 2, 9.88, oy + 0.36)
    box(s, 9.9, oy, 2.8, 0.72, fill)
    text(s, 10.05, oy, 2.6, 0.72, [{"t": h, "size": 13, "bold": True, "color": hc}, {"t": d, "size": 11}],
         anchor=MSO_ANCHOR.MIDDLE)

box(s, 0.6, 6.2, 12.1, 0.6, AMBER_SOFT)
text(s, 0.8, 6.2, 11.8, 0.6, [{"t": [("The gateway decides, not the model. ", {"bold": True}),
                                     ("An interruption beats a duplicate.", {})], "size": 14, "align": PP_ALIGN.CENTER}],
     anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: Save each step before acting. If the write times out: unknown, not failed.\n\n"
         "Say (top row, ~30 s): \"The employee starts a run; the login is checked. The agent reads with the employee's token. "
         "When it wants to write, the exact issue is saved and the run waits, minutes or hours, with nothing in memory. "
         "The employee approves the exact action once. Then the gateway saves a write record first, and only then calls the tool.\"\n"
         "Say (branch, ~30 s): \"Now the case from the brief: the write times out. We don't know if the issue was created. "
         "So it's UNKNOWN, not failed. We look for our key in the tracker. Found: done, no duplicate. Not found: no blind retry, "
         "a person checks. Can't check: tell the person and check again later.\"\n\n"
         "What is saved at each step (if asked): start = run id, employee, agent + policy versions, RUNNING; read = every step; "
         "ask to write = the exact proposal, WAITING_FOR_APPROVAL, 24 h expiry; approve = who, when, fingerprint; write = record "
         "PENDING, then DONE + issue id.\n"
         "- Write key = run id + step number (run-881-step-3). The same every time that step runs; hidden in the issue so we can search for it.\n"
         "- Retry only if the tracker supports idempotency keys. A search miss, even twice, can't prove the write didn't happen.\n"
         "- The approve click brings a fresh token; resume uses the same agent, policy and tool versions.\n"
         "- Other failures: model timeout -> retry, then another approved model; read timeout -> retry; crash -> another worker "
         "continues from the last saved step, and the write record stops a repeat.")

# =====================================================================
# 8. Deep dive 1: approval, as it works in the demo
# =====================================================================
s = new_slide(8, "Deep dive 1: Human approval", "The employee approves the exact action, once, for a limited time.")

# left: the approval prompt exactly as the demo prints it
text(s, 0.6, 1.62, 6.4, 0.3, [{"t": "IN THE DEMO: ANNA'S TERMINAL", "size": 11, "bold": True, "color": MUTED}])
box(s, 0.6, 1.95, 6.4, 3.75, NAVY)
term = [("$ python -m gateway triage --repo team/brick-app", LINE, False),
        ("Started run 881 for anna", WHITE, False),
        ("  [step 1] get_run_logs(run_id=123)", WHITE, False),
        ("  [step 2] read_file(path='app/config.py')", WHITE, False),
        ("=" * 46, LINE, False),
        ("  The agent wants to run: create_issue", AMBER, True),
        ("  (expires in 24.0 h)", AMBER, False),
        ("  --- title ---", LINE, False),
        ("  CI failure on main: CONFIG_PATH not set", WHITE, False),
        ("  --- body ---  (full text, exactly as sent)", LINE, False),
        ("=" * 46, LINE, False),
        ("Approve? [y]es / [n]o / [l]ater: _", AMBER, True)]
text(s, 0.8, 2.05, 6.05, 3.55, [{"t": t, "size": 13, "font": MONO, "color": c, "bold": b} for t, c, b in term],
     anchor=MSO_ANCHOR.MIDDLE)
answers = [("y", "the write runs, once", GREEN_SOFT), ("n", "nothing is written", RED_SOFT),
           ("l", "the run waits in the DB", AMBER_SOFT)]
for i, (k, d, fill) in enumerate(answers):
    x = 0.6 + i * 2.18
    box(s, x, 5.88, 2.04, 0.92, fill)
    text(s, x + 0.12, 5.88, 1.85, 0.92, [{"t": k, "size": 18, "bold": True, "font": MONO, "color": NAVY},
                                         {"t": d, "size": 12}], anchor=MSO_ANCHOR.MIDDLE)

# right: the checks the API runs when the answer arrives
section_head(s, 7.3, 1.62, 5.4, "On approve, the gateway's API checks", size=16)
checks = [("The person who started the run?", "403"),
          ("Still waiting, not already decided?", "409"),
          ("Not expired (24 h)?", "409"),
          ("Same fingerprint as the saved action?", "409")]
for i, (c, code) in enumerate(checks):
    y = 2.08 + i * 0.56
    box(s, 7.3, y, 5.4, 0.48, LIGHT)
    text(s, 7.45, y, 4.3, 0.48, [{"t": c, "size": 13}], anchor=MSO_ANCHOR.MIDDLE)
    label_box(s, 11.85, y + 0.07, 0.72, 0.34, RED_SOFT, [{"t": code, "size": 11, "bold": True, "font": MONO, "color": RED,
                                                          "align": PP_ALIGN.CENTER}], margin=0.02)
section_head(s, 7.3, 4.35, 5.4, "Saved in the approvals table", size=16)
box(s, 7.3, 4.78, 5.4, 0.92, NAVY)
text(s, 7.5, 4.78, 5.1, 0.92, [{"t": "key run-881-step-3 · fp aaa1121626c8ecbd", "size": 11, "font": MONO, "color": WHITE},
                               {"t": "PENDING → APPROVED by anna · used = 1", "size": 11, "font": MONO, "color": AMBER}],
     anchor=MSO_ANCHOR.MIDDLE)
box(s, 7.3, 5.88, 5.4, 0.92, TEAL_SOFT)
text(s, 7.5, 5.88, 5.1, 0.92, [{"t": "Proven by python -m gateway.selftest", "size": 13, "bold": True, "color": NAVY},
                               {"t": "Ben → 403 · double-click → 409 · changed → 409 · model not asked again",
                                "size": 11}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: The employee approves the exact action, once, for a limited time.\n\n"
         "Say (left): \"This is my demo. When the agent wants to create an issue, the gateway pauses the run and shows the "
         "exact title and body that will be sent, not a summary written by the model. Anna can say yes, no, or later. "
         "'Later' is the interesting one: the run just waits in the database, I can even restart the gateway, and come back "
         "with 'watch 881'.\"\n"
         "Say (right): \"When the answer arrives, the API checks four things. Only the person who started the run can approve; "
         "Ben gets a 403. An approval can be used once; a double-click gets a 409. It expires after 24 hours. And the "
         "fingerprint, a hash of the tool and its exact input, must match what Anna saw; if anything changed, it needs a new "
         "approval. Then a worker continues the run: it finishes the pending tool call without asking the model again.\"\n\n"
         "How it works in the code: the tool runner sees a write -> saves the approval (key, fingerprint, expiry) and sets "
         "the run to WAITING_FOR_APPROVAL -> the worker lets go. POST /runs/{id}/approval runs the checks and sets the run back "
         "to RUNNING -> a worker picks it up, rebuilds the conversation from the saved steps, and runs the write with the key.\n\n"
         "In production (differences from the demo): an Approve button in the team's app instead of y/n; the click carries a "
         "fresh SSO token; the write uses the employee's own GitHub token (the demo still uses my login).\n"
         "Failure cases (if asked): permissions removed overnight -> the tool refuses with the fresh token; injected text in "
         "the body -> Anna sees the exact body first; never answers -> expires, nothing written; the tool is disabled during "
         "the wait -> resume checks and stops.\n"
         "Trade-offs: every write approved (safe, more clicks); only the initiating employee approves (simple, add team leads "
         "later). After the pilot: ~100% approval -> consider auto-approve; many rejections -> an agent quality signal.")

# =====================================================================
# 9. Deep dive 2: cost controls
# =====================================================================
s = new_slide(9, "Deep dive 2: Cost controls", "The team declares a limit. The gateway enforces it.")
section_head(s, 0.6, 1.65, 6.5, "Three levels of control")
levels = [("Per call", "Cap output tokens, trim big tool output", "Model router"),
          ("Per run", "€ limit in the agent definition", "Run engine"),
          ("Per team", "Monthly budget, alert at 80%", "API")]
for i, (h, d, who) in enumerate(levels):
    y = 2.1 + i * 1.57
    box(s, 0.6, y, 6.5, 1.42, LIGHT)
    badge(s, 0.8, y + 0.47, 0.48, str(i + 1))
    text(s, 1.5, y, 3.75, 1.42, [{"t": h, "size": 17, "bold": True, "color": NAVY, "after": 2},
                                 {"t": d, "size": 14}], anchor=MSO_ANCHOR.MIDDLE)
    text(s, 5.4, y, 1.6, 1.42, [{"t": "Checked by", "size": 11, "color": MUTED},
                                {"t": who, "size": 14, "bold": True, "color": TEAL}], anchor=MSO_ANCHOR.MIDDLE)
section_head(s, 7.5, 1.65, 5.2, "The per-run check")
label_box(s, 7.5, 2.1, 5.2, 0.75, LIGHT,
          [{"t": "After each call: tokens × registry price = € added to the run", "size": 14, "align": PP_ALIGN.CENTER}])
arrow(s, 10.1, 2.85, 10.1, 3.1)
label_box(s, 7.5, 3.1, 5.2, 0.8, NAVY,
          [{"t": "Before the next model call:", "size": 13, "color": WHITE, "align": PP_ALIGN.CENTER},
           {"t": "spent ≥ limit ?", "size": 15, "bold": True, "color": AMBER, "font": MONO, "align": PP_ALIGN.CENTER}])
arrow(s, 8.75, 3.9, 8.75, 4.2)
arrow(s, 11.45, 3.9, 11.45, 4.2)
label_box(s, 7.5, 4.2, 2.5, 1.05, GREEN_SOFT, [{"t": "No", "size": 15, "bold": True}, {"t": "Call the model", "size": 14}])
label_box(s, 10.2, 4.2, 2.5, 1.05, RED_SOFT, [{"t": "Yes: stop", "size": 15, "bold": True, "color": RED},
                                              {"t": "Steps are kept", "size": 14}])
box(s, 7.5, 5.55, 5.2, 1.25, AMBER_SOFT)
text(s, 7.7, 5.55, 4.8, 1.25, [{"t": "Every run has a cost in €.", "size": 15, "bold": True, "color": NAVY},
                               {"t": "Every team sees its total.", "size": 15}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: The team declares a limit. The gateway enforces it.\n\n"
         "Say: \"One run costs very little. Thousands of runs a day from 20 teams, with personal API keys and no limits, is how "
         "a surprise bill happens. The gateway sees every model call, so it's the one place that can control cost.\"\n"
         "- Per call: output token caps; tools trim big outputs (only the end of a long build log).\n"
         "- Per run: max_cost_per_run_eur in the agent definition. Prices come from the model registry. Checked BEFORE each "
         "model call, because money spent can't be taken back. Over the limit: FAILED, reason in the audit log, steps kept.\n"
         "- Per team: the API sums this month's cost when a run starts; blocks new runs when the budget is used up; warns at 80%.\n"
         "- In my demo: per call and per run are built (prices in models.yaml, the check in worker.py, self-test case F stops a "
         "run after one call). Team budgets are designed, not built.\n\n"
         "Failure cases (if asked): the agent loops -> max_steps or the € limit stops it; one call costs more than expected -> "
         "over by at most one call; budget runs out during an approval wait -> let that run finish, block only new runs; a useful "
         "run hits its limit -> raise it and resume, no paying twice; prices change -> update the registry once.\n"
         "Trade-offs: hard stop vs only warnings; check before each call vs estimate up front; warn at 80% then block. "
         "After the pilot: limits from real data (2x p95 run cost), prompt caching, cheaper models for easy steps.")

# =====================================================================
# 10. Alternatives, open questions, delivery + validation, close
# =====================================================================
s = new_slide(10, "Trade-offs, open questions and the plan", "Start narrow, prove it is safe, then widen.")
# column 1: alternatives and trade-offs
section_head(s, 0.6, 1.62, 4.2, "Alternatives and trade-offs", size=16)
tos = [("Gateway runs the loop", "vs each team runs its own", "team freedom"),
       ("Every write needs approval", "vs only high-risk writes", "more clicks"),
       ("Employee's token for tools", "vs one powerful gateway account", "needs tools that accept it")]
for i, (h, alt, give) in enumerate(tos):
    y = 2.05 + i * 1.25
    box(s, 0.6, y, 4.2, 1.12, BLUE_SOFT)
    text(s, 0.78, y, 3.9, 1.12, [{"t": h, "size": 14, "bold": True, "color": NAVY},
                                 {"t": alt, "size": 12, "color": MUTED},
                                 {"t": [("Give up: ", {"bold": True}), (give, {})], "size": 12}], anchor=MSO_ANCHOR.MIDDLE)
# column 2: open questions
section_head(s, 5.0, 1.62, 3.5, "Open questions", size=16)
qs = [("Can we search the tracker for our write key?", "tool owners"),
      ("Do all tools accept a user token?", "identity team"),
      ("Which data may go to which provider?", "security, legal")]
for i, (q, who) in enumerate(qs):
    y = 2.05 + i * 1.25
    box(s, 5.0, y, 3.45, 1.12, AMBER_SOFT)
    badge(s, 5.13, y + 0.36, 0.4, "?", fill=AMBER, color=NAVY, size=14)
    text(s, 5.65, y, 2.72, 1.12, [{"t": q, "size": 13, "bold": True}, {"t": "Ask: " + who, "size": 11, "color": MUTED}],
         anchor=MSO_ANCHOR.MIDDLE)
# column 3: delivery and validation
section_head(s, 8.65, 1.62, 4.1, "Delivery and validation", size=16)
phases = [("Foundations", "a read-only agent runs in a sandbox"),
          ("Safe writes", "0 duplicates in 1,000 injected timeouts"),
          ("Pilot", "one team, weekly, no incidents"),
          ("Second team", "first run within a day")]
for i, (h, done) in enumerate(phases):
    y = 2.05 + i * 0.94
    box(s, 8.65, y, 4.05, 0.82, LIGHT)
    badge(s, 8.78, y + 0.19, 0.44, str(i + 1))
    text(s, 9.35, y, 3.3, 0.82, [{"t": h, "size": 14, "bold": True, "color": NAVY},
                                 {"t": [("Done when: ", {"bold": True, "color": TEAL}), (done, {})], "size": 11}],
         anchor=MSO_ANCHOR.MIDDLE)
box(s, 0.6, 5.92, 12.1, 0.88, NAVY)
text(s, 0.9, 5.92, 11.5, 0.88, [{"t": "\"Zero duplicate writes is the one number that must not move. Start narrow, prove it is safe, then widen.\"",
                                 "size": 16, "bold": True, "color": AMBER, "align": PP_ALIGN.CENTER}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: Start narrow, prove it is safe, then widen.\n\n"
         "Say (left): \"Three choices I made, and what each costs me.\" More decisions if asked: a normal database for state "
         "(vs a workflow engine like Temporal; revisit if it grows); rule-based model choice (easy to audit, maybe not always "
         "cheapest); metadata-only logs (harder debugging); a hard cost limit per run.\n"
         "Say (middle): \"Three things I'd need to find out before committing.\" Also open: how long may a run wait for approval "
         "(I assumed 24 h)? Who sets team budgets and keeps prices up to date?\n"
         "Say (right): \"Four phases, about three months, each with a test it must pass.\" Reads first because they're low risk; "
         "writes are proven with fault injection before real users touch them.\n"
         "Validated by: unit tests per status change, fault injection (kill workers, time out writes, deliver twice), contract "
         "tests per tool, a security review with prompt-injection tests, each team's tests in CI. Pilot metrics: duplicate "
         "writes = 0, approval vs rejection rate, cost per run and per team, time to first run.\n\n"
         "Closing: The pilot will show where I'm wrong. The first things I'd watch are duplicate writes, which must stay at zero, "
         "approval rejections, and cost per team. I'd rather start narrow and safe, and earn the right to widen.")

# =====================================================================
# 11. Behind the scenes: this repo
# =====================================================================
s = new_slide(11, "Behind the scenes", dark=True)
text(s, 0.6, 1.12, 12.1, 0.42, [{"t": "How I prepared this: build the agent, feel the problems, design the fix, prove it in code.",
                                 "size": 17, "italic": True, "color": LINE}])
# left: the repo as a file tree
text(s, 0.6, 1.72, 6.4, 0.3, [{"t": "THE REPO", "size": 11, "bold": True, "color": AMBER}])
box(s, 0.6, 2.05, 6.4, 3.35, NAVY_2, line=LINE, line_w=0.75)
tree = [("agentic_ai/", "", WHITE),
        ("├── triage/", "the CI triage agent, laptop version", AMBER),
        ("├── gateway/", "a mini gateway: FastAPI · SQLite", AMBER),
        ("│   └── selftest.py", "6 failure cases, no API key", LINE),
        ("├── lego/", "design docs 01–14 + diagrams", AMBER),
        ("│   └── *.pptx", "this deck, built from code", LINE),
        ("└── docs/", "my notes on how agents work", AMBER)]
text(s, 0.85, 2.15, 6.0, 3.15, [{"t": [(path.ljust(22), {"color": c}), (desc, {"color": LINE, "font": FONT, "size": 14})],
                                 "size": 15, "font": MONO, "after": 6} for path, desc, c in tree],
     anchor=MSO_ANCHOR.MIDDLE)
# right: how I worked, in four steps
text(s, 7.4, 1.72, 5.3, 0.3, [{"t": "HOW I WORKED", "size": 11, "bold": True, "color": AMBER}])
steps = [("Built the agent first", "ran it on my laptop and wrote down 16 problems"),
         ("Designed the gateway", "one doc per topic: requirements to delivery"),
         ("Built a small version", "approval, write keys and cost limits really work"),
         ("Tested the hard cases", "timeouts, crashes, double-clicks, cost limits")]
for i, (h, d) in enumerate(steps):
    y = 2.05 + i * 0.86
    box(s, 7.4, y, 5.3, 0.74, NAVY_2)
    badge(s, 7.55, y + 0.15, 0.44, str(i + 1))
    text(s, 8.15, y, 4.45, 0.74, [{"t": h, "size": 14, "bold": True, "color": WHITE},
                                  {"t": d, "size": 12, "color": LINE}], anchor=MSO_ANCHOR.MIDDLE)
# bottom: where to find it
box(s, 0.6, 5.75, 12.1, 1.05, AMBER)
text(s, 0.85, 5.75, 6.5, 1.05, [{"t": "github.com/binibenny95/agentic_ai", "size": 20, "bold": True, "font": MONO, "color": NAVY}],
     anchor=MSO_ANCHOR.MIDDLE)
text(s, 7.4, 5.75, 5.1, 1.05, [{"t": "Try it in seconds:", "size": 13, "bold": True, "color": NAVY},
                               {"t": "python -m gateway.selftest", "size": 14, "font": MONO, "bold": True, "color": NAVY}],
     anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: Build the agent, feel the problems, design the fix, prove it in code.\n\n"
         "Say: \"One last slide on how I prepared. I didn't start from the diagram. I built a real agent first, a CI triage "
         "agent that reads a failed build and creates a GitHub issue, and ran it on my laptop. Writing down what went wrong "
         "gave me 16 concrete problems, and those became the requirements. Then I designed the gateway one topic at a time, "
         "and built a small version to check the design holds up: approval with resume, write keys, and cost limits really "
         "work, and the self-test runs the hard cases: timeouts, crashes, double-clicks and the cost limit. It's all in this "
         "repo, including the script that builds this deck.\"\n\n"
         "If asked what's real vs designed: see slide 5 (real: approval + resume, write keys, cost limit per run; stand-ins: "
         "SQLite, YAML, fake logins; not built: token broker, team budgets).\n"
         "Before showing the link: the repo is private, so share it or make it public, and push the latest changes.")

prs.save(OUT)
print(f"saved {OUT}")
