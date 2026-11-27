"""Build the Agent Execution Gateway interview deck.

Run:  python lego/deck/build_deck.py
Output: lego/deck/Agent-Execution-Gateway-reviewed.pptx
"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).parent
OUT = HERE / "Agent-Execution-Gateway-reviewed.pptx"
ARCH_PNG = HERE / "architecture-network.png"

# ---------- palette ----------
NAVY = RGBColor(0x1B, 0x2A, 0x41)
NAVY_2 = RGBColor(0x2C, 0x3E, 0x5C)
INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x64, 0x74, 0x8B)
LIGHT = RGBColor(0xF1, 0xF5, 0xF9)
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
TOTAL = 14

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


def box(slide, x, y, w, h, fill, line=None, rounded=True, shape=None, line_w=1.0, name=None):
    kind = shape or (MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE)
    s = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        s.name = name
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = min(0.12, 0.12 * 1.2 / max(min(w, h), 0.3))
    s.shadow.inherit = False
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


def new_slide(n, title, subtitle=None, dark=False):
    s = prs.slides.add_slide(TITLE_ONLY)
    if dark:
        bg = s.background.fill
        bg.solid()
        bg.fore_color.rgb = NAVY
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.6), Inches(0.38), Inches(12.1), Inches(0.75)
    tf = t.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", 0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = title
    _apply_font(r, 32, True, WHITE if dark else NAVY, False, FONT)
    if subtitle:
        text(s, 0.6, 1.08, 12.1, 0.45, [{"t": subtitle, "size": 17, "italic": True, "color": MUTED}])
    if n > 1:
        text(s, 0.6, 7.03, 6, 0.3, [{"t": "Agent Execution Gateway · v1 design", "size": 10, "color": MUTED}])
        text(s, 11.7, 7.03, 1.0, 0.3, [{"t": f"{n} / {TOTAL}", "size": 10, "color": MUTED, "align": PP_ALIGN.RIGHT}])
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
for i, (num, lbl) in enumerate([("1", "Deep dive: Human approval"),
                                ("2", "Deep dive: Agent onboarding & developer experience")]):
    y = 4.85 + i * 0.7
    box(s, 0.6, y, 6.6, 0.55, NAVY_2)
    badge(s, 0.72, y + 0.09, 0.37, num, size=13)
    text(s, 1.25, y, 5.9, 0.55, [{"t": lbl, "size": 15, "color": WHITE}], anchor=MSO_ANCHOR.MIDDLE)
# motif: three teams -> one gateway -> tools
for i in range(3):
    y = 2.3 + i * 1.05
    box(s, 9.2, y, 0.9, 0.7, NAVY_2, line=LINE, line_w=0.75)
    text(s, 9.2, y, 0.9, 0.7, [{"t": f"Team {'ABC'[i]}", "size": 11, "color": LINE, "align": PP_ALIGN.CENTER}],
         anchor=MSO_ANCHOR.MIDDLE)
    arrow(s, 10.1, y + 0.35, 10.6, 3.4 + (i - 1) * 0.5, color=LINE, width=1.25)
label_box(s, 10.6, 2.45, 1.15, 1.9, AMBER,
          [{"t": "Gateway", "size": 14, "bold": True, "color": NAVY, "align": PP_ALIGN.CENTER}])
arrow(s, 11.75, 3.4, 12.2, 3.4, color=LINE, width=1.25)
label_box(s, 12.2, 2.75, 0.75, 1.3, NAVY_2,
          [{"t": "Tools", "size": 11, "color": LINE, "align": PP_ALIGN.CENTER}], line=LINE)
notes(s, "Key line: A small, safe v1 — with deep dives on human approval and onboarding.\n\n"
         "Opening: Before designing, I made a few assumptions. Please correct me if any are wrong, "
         "because they change the design.")

# =====================================================================
# 2. Problem
# =====================================================================
s = new_slide(2, "The problem", "Every team rebuilds the same risky parts. Solve them once.")
# left: today
box(s, 0.6, 1.8, 5.95, 3.55, LIGHT)
section_head(s, 0.85, 1.92, 5, "Today", size=16)
for i in range(3):
    y = 2.45 + i * 0.95
    label_box(s, 0.85, y, 1.2, 0.65, WHITE, [{"t": f"Team {'ABC'[i]}", "size": 13, "bold": True, "align": PP_ALIGN.CENTER}], line=LINE)
    arrow(s, 2.05, y + 0.325, 2.35, y + 0.325)
    label_box(s, 2.35, y, 2.1, 0.65, AMBER_SOFT, [{"t": "Own stack, own controls", "size": 13, "align": PP_ALIGN.CENTER}])
    arrow(s, 4.45, y + 0.325, 4.75, y + 0.325)
    label_box(s, 4.75, y, 1.55, 0.65, WHITE, [{"t": "Models + tools", "size": 13, "align": PP_ALIGN.CENTER}], line=LINE)
# right: with gateway
box(s, 6.78, 1.8, 5.95, 3.55, LIGHT)
section_head(s, 7.03, 1.92, 5, "With the gateway", size=16)
for i in range(3):
    y = 2.45 + i * 0.95
    label_box(s, 7.03, y, 1.2, 0.65, WHITE, [{"t": f"Team {'ABC'[i]}", "size": 13, "bold": True, "align": PP_ALIGN.CENTER}], line=LINE)
    arrow(s, 8.23, y + 0.325, 8.75, 3.42 + (i - 1) * 0.6)
label_box(s, 8.75, 2.45, 2.05, 2.55, NAVY,
          [{"t": "Agent Execution Gateway", "size": 15, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER, "after": 6},
           {"t": "models · tools · identity · approval · retries · monitoring", "size": 12, "color": LINE, "align": PP_ALIGN.CENTER}])
arrow(s, 10.8, 3.72, 11.15, 3.72)
label_box(s, 11.15, 3.05, 1.35, 1.35, WHITE, [{"t": "Models + tools", "size": 13, "align": PP_ALIGN.CENTER}], line=LINE)
# problems
probs = [("Duplication", "The same work is done many times"),
         ("Inconsistent controls", "Each team follows different security rules"),
         ("Operational risk", "No one sees the full picture")]
for i, (h, d) in enumerate(probs):
    x = 0.6 + i * 4.1
    box(s, x, 5.6, 3.9, 1.2, RED_SOFT)
    badge(s, x + 0.2, 5.82, 0.42, "!", fill=RED, color=WHITE, size=16)
    text(s, x + 0.8, 5.68, 3.0, 1.05, [{"t": h, "size": 16, "bold": True, "after": 2},
                                       {"t": d, "size": 13, "color": INK}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: Every team rebuilds the same risky parts. Solve them once.\n\n"
         "- Today each team builds model integrations, tool connectors, auth, retries and monitoring itself.\n"
         "- That gives duplication, inconsistent controls and operational risk.\n"
         "- The gateway handles the common, risky parts in one place; teams focus on what their agent does.")

# =====================================================================
# 3. Assumptions
# =====================================================================
s = new_slide(3, "Assumptions", "Please correct me if any of these is wrong — they change the design.")
rows = [
    ("Login already exists", "Company single sign-on gives the gateway the employee's login token.",
     "We don't design login."),
    ("Tools check permissions themselves", "Docs, issue tracker and source control accept the user's token.",
     "We pass identity on; we don't copy permissions."),
    ("Small start", "One pilot team, a few thousand runs a day. Safety over speed.",
     "No big-scale design needed."),
    ("Every write needs approval", "A gateway rule for all agents. The pilot's only write tool: create issue.",
     "One rule for everyone; one write path to make safe."),
    ("Teams own the brain, the gateway owns the hands", "Teams: prompt, instructions, tools needed. Gateway: runs the loop, makes every call.",
     "A clear split between gateway and teams."),
]
text(s, 8.15, 1.62, 4.5, 0.3, [{"t": "WHY IT KEEPS V1 SIMPLE", "size": 11, "bold": True, "color": MUTED}])
for i, (h, d, why) in enumerate(rows):
    y = 1.95 + i * 1.0
    box(s, 0.6, y, 12.1, 0.9, LIGHT)
    badge(s, 0.8, y + 0.22, 0.46, str(i + 1))
    text(s, 1.5, y + 0.06, 6.4, 0.8, [{"t": h, "size": 16, "bold": True, "after": 1},
                                      {"t": d, "size": 13, "color": INK}], anchor=MSO_ANCHOR.MIDDLE)
    text(s, 8.15, y, 4.4, 0.9, [{"t": why, "size": 14, "color": TEAL, "bold": True}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: Please correct me if any of these is wrong; they change the design.\n\n"
         "If one is wrong: tools can't take a user token -> the gateway needs its own permission check for that tool. "
         "Much higher load -> add a queue and more workers; the design stays. Code changes needed in v1 -> add a second "
         "write tool with the same approval and safe-write rules.")

# =====================================================================
# 4. Requirements + risks
# =====================================================================
s = new_slide(4, "Requirements and risks", "I designed around three risks: permission leak, duplicate write, secrets in logs.")
section_head(s, 0.6, 1.7, 4, "What it must do")
fr = ["Start a run for a logged-in employee", "Pick only approved, active models", "Call tools as the employee",
      "Pause before writes, resume later", "Never repeat a write", "Record who, what, model, rules, cost",
      "Let teams register agents and tools"]
for i, t in enumerate(fr):
    y = 2.2 + i * 0.64
    badge(s, 0.6, y + 0.07, 0.42, f"F{i + 1}", fill=TEAL, color=WHITE, size=11)
    text(s, 1.15, y, 3.5, 0.56, [{"t": t, "size": 14}], anchor=MSO_ANCHOR.MIDDLE)

section_head(s, 4.95, 1.7, 4, "How well (v1 targets)")
nf = [("Security", "Never exceed the employee's permissions"), ("Write safety", "Zero duplicate writes"),
      ("Durability", "Survives restarts; waits hours"), ("Log privacy", "Logs hold metadata only"),
      ("Cost", "Visible per team and per agent")]
for i, (h, d) in enumerate(nf):
    y = 2.2 + i * 0.9
    box(s, 4.95, y, 3.85, 0.78, LIGHT)
    text(s, 5.1, y, 3.6, 0.78, [{"t": h, "size": 13, "bold": True, "color": NAVY},
                                {"t": d, "size": 14}], anchor=MSO_ANCHOR.MIDDLE)

section_head(s, 9.15, 1.7, 3.6, "Top 3 risks", color=RED)
risks = [("Permission leak", "Defence: the employee's token on every tool call"),
         ("Duplicate write", "Defence: approval + never-repeat check"),
         ("Secrets in logs", "Defence: metadata-only logs")]
for i, (h, d) in enumerate(risks):
    y = 2.2 + i * 1.05
    box(s, 9.15, y, 3.55, 0.92, RED_SOFT)
    text(s, 9.3, y, 3.3, 0.92, [{"t": h, "size": 15, "bold": True, "color": RED},
                                {"t": d, "size": 13}], anchor=MSO_ANCHOR.MIDDLE)
box(s, 9.15, 5.4, 3.55, 1.4, None, line=LINE)
text(s, 9.3, 5.45, 3.3, 1.3, [{"t": "Not in v1", "size": 14, "bold": True, "color": MUTED, "after": 2},
                              {"t": "Code changes · background agents · multiple agents · automatic undo · smart routing",
                               "size": 13, "color": MUTED}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: I designed around three risks: permission leak, duplicate write, secrets in logs.\n\n"
         "- Functional requirements map to the scenario steps in the case.\n"
         "- Other targets: business-hours availability (~99.5%), the gateway adds little latency vs model time.\n"
         "- v1 scope in one sentence: one pilot agent, read tools plus one safe write, every call through the gateway.")

# =====================================================================
# 5. Architecture
# =====================================================================
s = new_slide(5, "Architecture", "The gateway runs the loop and makes every call. Teams never hold user tokens.")
s.shapes.add_picture(str(ARCH_PNG), Inches(0.5), Inches(1.7), width=Inches(8.3))
box(s, 9.1, 1.8, 3.6, 1.55, AMBER_SOFT)
text(s, 9.3, 1.85, 3.3, 1.45, [{"t": "5 + 2", "size": 36, "bold": True, "color": NAVY},
                               {"t": "components + stores. Small on purpose.", "size": 14}], anchor=MSO_ANCHOR.MIDDLE)
cards = [("The gateway runs the loop", "Teams register an agent definition; the gateway does the rest."),
         ("Every call goes through it", "That's how one set of rules applies to every team."),
         ("Red numbers = trust boundaries", "Explained on the next slide.")]
for i, (h, d) in enumerate(cards):
    y = 3.55 + i * 1.12
    box(s, 9.1, y, 3.6, 1.0, LIGHT)
    text(s, 9.3, y, 3.3, 1.0, [{"t": h, "size": 15, "bold": True, "color": NAVY},
                               {"t": d, "size": 13}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: The gateway runs the loop and makes every call. Teams never hold user tokens.\n\n"
         "Components: API (front door: login check, start runs, approvals) · Run engine (the loop, saves every step) · "
         "Model router (approved model, one API for all providers) · Tool runner (rules, employee's token, no repeated writes) · "
         "Audit and cost log (metadata only). Stores: Run store, Registry (agents, tools).\n"
         "Why the gateway runs the loop: all state is in one place, so pause/resume is 'load and continue'. "
         "Trade-off: teams get less freedom than custom code.")

# =====================================================================
# 6. Gateway vs team + trust boundaries
# =====================================================================
s = new_slide(6, "Who owns what, and where we check", "Model output is never trusted. It's checked before every tool call.")
box(s, 0.6, 1.75, 5.6, 2.65, BLUE_SOFT)
text(s, 0.85, 1.75, 5.2, 2.65,
     [{"t": "The gateway owns", "size": 18, "bold": True, "color": NAVY, "after": 6}] +
     [{"t": t, "size": 15, "bullet": True, "after": 4} for t in
      ["Login check and calling tools as the user", "Model choice and talking to providers",
       "Approval before writes", "Saving state, pause and resume", "Logs, audit and cost"]],
     anchor=MSO_ANCHOR.MIDDLE)
box(s, 0.6, 4.6, 5.6, 2.22, AMBER_SOFT)
text(s, 0.85, 4.6, 5.2, 2.22,
     anchor=MSO_ANCHOR.MIDDLE, paras=
     [{"t": "The product team owns", "size": 18, "bold": True, "color": NAVY, "after": 6}] +
     [{"t": t, "size": 15, "bullet": True, "after": 4} for t in
      ["The agent's prompt and instructions", "Which tools the agent needs",
       "The app where people chat and approve", "Answer quality and their own tests"]])

section_head(s, 6.6, 1.7, 6, "Trust boundaries")
tb = [("Employee → gateway", "Verify the login token with company SSO."),
      ("Model output → tool call", "Not trusted. Check tool list, input format and approval rule."),
      ("Gateway → model providers", "Data leaves the company: only registry-allowed models and regions."),
      ("Gateway → tools", "Use the employee's token, so the tool enforces their permissions.")]
for i, (h, d) in enumerate(tb):
    y = 2.15 + i * 0.78
    badge(s, 6.6, y + 0.12, 0.42, str(i + 1), fill=RED, color=WHITE)
    text(s, 7.2, y, 5.5, 0.72, [{"t": h, "size": 14, "bold": True}, {"t": d, "size": 13, "color": INK}],
         anchor=MSO_ANCHOR.MIDDLE)
section_head(s, 6.6, 5.3, 6, "Two identities", size=16)
for i, (h, d) in enumerate([("Employee's (delegated)", "Every tool call on user data"),
                            ("Gateway's own (workload)", "Model calls, logs, background checks")]):
    x = 6.6 + i * 3.1
    box(s, x, 5.72, 2.95, 1.1, LIGHT)
    text(s, x + 0.15, 5.72, 2.7, 1.1, [{"t": h, "size": 14, "bold": True, "color": TEAL},
                                       {"t": d, "size": 13}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: Model output is never trusted. It's checked before every tool call.\n\n"
         "- Prompt injection example: a document says 'ignore your instructions...'. The gateway still only allows tools in "
         "the agent's definition, checks the input format, and requires approval for writes.\n"
         "- The gateway's own identity is never used to read or write user data.")

# =====================================================================
# 7. Runtime happy path
# =====================================================================
s = new_slide(7, "One run, step by step", "Save each step before acting. While waiting, the run lives only in the database.")
steps = [
    ("Start", "API checks the login token; the run is created.", "run id, employee, agent + policy versions, RUNNING"),
    ("Pick a model", "Registry filter: active, approved, tool use, allowed data.", "model + version, and why"),
    ("Read docs & issues", "Reads are allowed. Called with the employee's token.", "audit metadata + encrypted content reference"),
    ("Propose a write", "Model asks for create_issue. A write needs approval.", "exact proposal in protected store; audit metadata, status, expiry"),
    ("Wait", "No worker held. Minutes or hours.", "nothing new: it's all already saved"),
    ("Approve", "Employee sees the exact issue. The click brings a fresh token.", "who, when, what they saw"),
    ("Write", "Save a write record first, then create the issue with a key.", "PENDING → DONE + issue id"),
    ("Finish", "Model answers with a link to the issue.", "COMPLETED, cost per step"),
]
for i, (h, d, saved) in enumerate(steps):
    row, col = divmod(i, 4)
    x = 0.6 + col * 3.07
    y = 1.8 + row * 2.6
    fill = AMBER_SOFT if h == "Wait" else LIGHT
    box(s, x, y, 2.85, 2.35, fill)
    badge(s, x + 0.15, y + 0.15, 0.42, str(i + 1))
    text(s, x + 0.7, y + 0.15, 2.05, 0.42, [{"t": h, "size": 16, "bold": True, "color": NAVY}], anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.18, y + 0.68, 2.55, 0.85, [{"t": d, "size": 13}])
    text(s, x + 0.18, y + 1.5, 2.55, 0.8, [{"t": [("Saved: ", {"bold": True, "color": TEAL}), (saved, {})], "size": 12}])
    if col < 3:
        arrow(s, x + 2.86, y + 1.17, x + 3.06, y + 1.17)
notes(s, "Key line: Save each step before acting. While waiting for approval, the run lives only in the database.\n\n"
         "- The run pins agent, policy and tool versions at start; resume uses those.\n"
         "- Write key = run id + step number, e.g. run-123-step-4. It's the same every time that step runs. "
         "It is also put into the issue (hidden line or label) so we can search for it.\n"
         "- Token expiry during a long wait is solved by the approval click carrying a fresh token.")

# =====================================================================
# 8. Write timeout
# =====================================================================
s = new_slide(8, "When the write times out", "Unknown, not failed. Retry only with tracker idempotency; otherwise stop and reconcile.")
label_box(s, 2.3, 1.75, 4.2, 0.62, RED_SOFT, [{"t": "create_issue times out", "size": 15, "bold": True, "color": RED, "align": PP_ALIGN.CENTER}])
arrow(s, 4.4, 2.37, 4.4, 2.62)
label_box(s, 2.3, 2.62, 4.2, 0.62, LIGHT, [{"t": [("Mark the write ", {}), ("UNKNOWN", {"bold": True}), (" (not failed)", {})],
                                            "size": 15, "align": PP_ALIGN.CENTER}])
arrow(s, 4.4, 3.24, 4.4, 3.5)
label_box(s, 1.9, 3.5, 5.0, 0.85, NAVY, [{"t": "Search the tracker for key", "size": 15, "color": WHITE, "align": PP_ALIGN.CENTER},
                                         {"t": "run-123-step-4", "size": 15, "bold": True, "color": AMBER, "font": MONO, "align": PP_ALIGN.CENTER}])
outs = [(0.6, GREEN_SOFT, "Found", "Mark DONE, save the issue id. No duplicate."),
        (3.3, AMBER_SOFT, "No idempotency guarantee", "Do not retry. NEEDS_ATTENTION; reconcile manually."),
        (6.0, RED_SOFT, "Can't check (tracker down)", "NEEDS_ATTENTION. Tell the employee; check again later.")]
for x, fill, h, d in outs:
    arrow(s, 4.4, 4.35, x + 1.2, 5.05)
    box(s, x, 5.05, 2.4, 1.75, fill)
    text(s, x + 0.12, 5.1, 2.16, 1.65, [{"t": h, "size": 14, "bold": True, "after": 3}, {"t": d, "size": 14}],
         anchor=MSO_ANCHOR.MIDDLE)
box(s, 8.85, 1.75, 3.85, 5.05, LIGHT)
text(s, 9.05, 1.85, 3.5, 4.9,
     [{"t": "The gateway decides — not the model", "size": 16, "bold": True, "color": NAVY, "after": 10}] +
     sum([[{"t": h, "size": 14, "bold": True, "color": TEAL}, {"t": d, "size": 14, "after": 9}] for h, d in [
         ("Unknown, not failed", "\"Failed\" invites a blind retry, and a duplicate."),
         ("Tracker deduplicates the key", "Same key on every retry; one side effect."),
         ("Retries need tracker support", "A search miss, even twice, cannot prove the write did not happen."),
         ("Ask a person if unsure", "An interruption beats a duplicate."),
     ]], []) +
     [{"t": "Other failures", "size": 14, "bold": True, "color": NAVY, "after": 2},
      {"t": "Model timeout → retry, then another approved model", "size": 13, "bullet": True, "after": 2},
      {"t": "Crash → continue from the last saved step", "size": 13, "bullet": True}])
notes(s, "Key line: Unknown, not failed. Retry only with tracker idempotency; otherwise stop and reconcile.\n\n"
         "- The background re-check is an example of the gateway's own (workload) identity: no employee is present, "
         "so it uses read-only access that may only look for the gateway's own keys.\n"
         "- Other failures: model timeout or rate limit -> retry, then another approved model; bad tool input -> send the "
         "error back once, then fail the step; read timeout -> retry; crash -> another worker continues from the last saved "
         "step and tracker idempotency prevents a repeated effect; rejected or expired -> nothing written.")

# =====================================================================
# 9. Deep dive 1: approval
# =====================================================================
s = new_slide(9, "Deep dive 1: Human approval", "The employee approves the exact action, once, for a limited time.")
box(s, 0.6, 1.75, 6.1, 5.05, WHITE, line=LINE, line_w=1.25)
text(s, 0.9, 1.9, 5.6, 0.45, [{"t": "The support agent wants to create an issue", "size": 17, "bold": True, "color": NAVY}])
fields = [("Where", "project BUILD-TOOLS"), ("Title", "Build X fails on main: missing env var"),
          ("Body", "full text, exactly as it will be sent")]
for i, (k, v) in enumerate(fields):
    y = 2.5 + i * 0.52
    text(s, 0.9, y, 1.0, 0.4, [{"t": k, "size": 14, "bold": True, "color": MUTED}])
    text(s, 1.9, y, 4.6, 0.4, [{"t": v, "size": 14, "italic": k == "Body"}])
box(s, 0.9, 4.15, 5.5, 1.2, LIGHT)
text(s, 1.05, 4.2, 5.2, 1.1, [{"t": "Agent's reason (written by AI)", "size": 13, "bold": True, "color": MUTED},
                              {"t": "\"The log shows CONFIG_PATH is not set...\"", "size": 14, "italic": True}],
     anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.9, 5.75, 2.2, 0.5, [{"t": "Expires in 23 h", "size": 14, "color": MUTED}], anchor=MSO_ANCHOR.MIDDLE)
label_box(s, 3.35, 5.7, 1.4, 0.6, WHITE, [{"t": "Reject", "size": 15, "bold": True, "align": PP_ALIGN.CENTER}], line=MUTED)
label_box(s, 4.95, 5.7, 1.45, 0.6, TEAL, [{"t": "Approve", "size": 15, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}])
text(s, 0.9, 6.38, 5.6, 0.35, [{"t": "Shown by the team's app · rules and record owned by the gateway", "size": 11, "color": MUTED}])

section_head(s, 7.1, 1.7, 5.6, "On approve, the gateway checks")
checks = ["Same employee who started the run?", "Not expired, not already used?",
          "Fingerprint matches the saved action?", "Resume on the pinned agent, policy and tool versions"]
for i, c in enumerate(checks):
    y = 2.25 + i * 0.85
    badge(s, 7.1, y + 0.1, 0.45, str(i + 1), fill=NAVY, color=WHITE)
    text(s, 7.75, y, 4.95, 0.65, [{"t": c, "size": 15, "bold": i == 3}], anchor=MSO_ANCHOR.MIDDLE)
    if i < 3:
        arrow(s, 7.325, y + 0.55, 7.325, y + 0.95)
box(s, 7.1, 5.75, 5.6, 1.05, TEAL_SOFT)
text(s, 7.3, 5.75, 5.25, 1.05, [{"t": "The tool call uses the fresh token, so the tool itself re-checks permissions.",
                                 "size": 14}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: The employee approves the exact action, once, for a limited time.\n\n"
         "- Rule: read tools need no approval; write tools always do. A gateway rule teams can't switch off.\n"
         "- Approval record: run id + step, action fingerprint (hash of tool + exact input), approver, time, decision, expiry, used yes/no.\n"
         "- Fields shown are the real tool input, not the model's description. The AI's reason is marked as AI text.\n"
         "- If a team ships agent v4 during the wait, a run started on v3 still finishes on v3.")

# =====================================================================
# 10. Deep dive 1: failures + trade-offs
# =====================================================================
s = new_slide(10, "Approval: failure cases and trade-offs", "Every write needs approval in v1. Pilot data tells us where to relax it.")
section_head(s, 0.6, 1.65, 6.6, "Failure cases")
fails = [("Double-click on Approve", "Second click finds it already used. Nothing happens."),
         ("Approves after expiry", "Refused. Nothing is written."),
         ("Permissions removed overnight", "Fresh token, so the tool itself refuses."),
         ("Injected text in the issue body", "The employee sees the exact body before approving."),
         ("Employee never answers", "The run expires. Nothing is written.")]
for i, (h, d) in enumerate(fails):
    y = 2.1 + i * 0.8
    box(s, 0.6, y, 6.6, 0.7, LIGHT)
    text(s, 0.8, y, 2.9, 0.7, [{"t": h, "size": 14, "bold": True}], anchor=MSO_ANCHOR.MIDDLE)
    text(s, 3.8, y, 3.3, 0.7, [{"t": d, "size": 13}], anchor=MSO_ANCHOR.MIDDLE)
section_head(s, 7.6, 1.65, 5.1, "Trade-offs")
tos = [("Every write needs approval", "vs only high-risk writes", "Safe and simple; costs some clicks."),
       ("Gateway owns approval", "vs each team builds its own", "Same safety control for everyone."),
       ("Resume on pinned versions", "vs always the latest", "Predictable; a fix doesn't reach waiting runs.")]
for i, (h, alt, why) in enumerate(tos):
    y = 2.1 + i * 1.33
    box(s, 7.6, y, 5.1, 1.2, BLUE_SOFT)
    text(s, 7.8, y, 4.8, 1.2, [{"t": [(h, {"bold": True, "color": NAVY}), ("  " + alt, {"color": MUTED, "size": 12})], "size": 14, "after": 2},
                               {"t": why, "size": 13}], anchor=MSO_ANCHOR.MIDDLE)
box(s, 0.6, 6.2, 12.1, 0.62, AMBER_SOFT)
text(s, 0.8, 6.2, 11.8, 0.62, [{"t": [("After the pilot: ", {"bold": True}),
                                      ("near-100% approval → consider auto-approve · frequent rejections → an agent quality signal", {})],
                                "size": 14}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: Every write needs approval in v1. The pilot data tells us where to relax it.\n\n"
         "More failure cases: a colleague tries to approve -> refused (only the initiating employee in v1); the action changes "
         "after approval -> fingerprint mismatch, new approval needed; the tool is disabled in the Registry during the wait -> "
         "resume checks it and stops.\nLater: 'approve by team lead' for higher-risk tools such as code changes.")

# =====================================================================
# 11. Deep dive 2: onboarding
# =====================================================================
s = new_slide(11, "Deep dive 2: Agent onboarding", "The safe way must be the easy way.")
flow = ["Write the agent definition", "Try it in the sandbox", "Add 10–30 test tasks", "Go to production", "Live, with a dashboard"]
for i, f in enumerate(flow):
    x = 0.6 + i * 2.45
    c = box(s, x, 1.75, 2.55, 0.95, NAVY if i != 3 else TEAL, shape=MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON)
    text(s, x + (0.55 if i else 0.15), 1.75, 1.65 if i else 2.0, 0.95,
         [{"t": f"{i + 1}  {f}", "size": 13, "bold": True, "color": WHITE}], anchor=MSO_ANCHOR.MIDDLE)
text(s, 7.95, 2.75, 3.0, 0.35, [{"t": "reads: automatic · writes: short review", "size": 12, "color": TEAL, "bold": True}])
yaml = ["agent: eng-support-agent", "version: 3", "owner: team-devex", "model:", "  needs: [tool_use]",
        "  data: internal", "tools:", "  - docs.search      # read", "  - issues.read      # read",
        "  - issues.create    # write → approval", "limits:", "  max_steps: 15", "  max_cost_per_run_eur: 0.50"]
box(s, 0.6, 3.3, 6.5, 3.5, NAVY)
text(s, 0.85, 3.4, 6.1, 3.35, [{"t": l, "size": 13, "font": MONO, "color": AMBER if l.endswith("approval") else WHITE}
                               for l in yaml], anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, 3.0, 6.5, 0.3, [{"t": "THE AGENT DEFINITION — the one file a team registers", "size": 11, "bold": True, "color": MUTED}])
section_head(s, 7.5, 3.25, 5.2, "Three API calls for the team's app", size=16)
apis = [("POST /runs", "start a run"), ("GET /runs/{id}", "status, steps, approval card"),
        ("POST /runs/{id}/approval", "approve or reject")]
for i, (e, d) in enumerate(apis):
    y = 3.72 + i * 0.6
    text(s, 7.5, y, 5.2, 0.5, [{"t": [(e, {"font": MONO, "bold": True, "color": NAVY}), ("  " + d, {})], "size": 13}],
         anchor=MSO_ANCHOR.MIDDLE)
box(s, 7.5, 5.65, 5.2, 1.15, AMBER_SOFT)
text(s, 7.7, 5.65, 1.9, 1.15, [{"t": "1 day", "size": 32, "bold": True, "color": NAVY}], anchor=MSO_ANCHOR.MIDDLE)
text(s, 9.55, 5.65, 3.05, 1.15, [{"t": "v1 goal: from idea to a first sandbox run", "size": 14}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: The safe way must be the easy way. First run within one day.\n\n"
         "- The team says WHAT it needs; the gateway decides HOW.\n"
         "- Versioned: each run keeps the version it started with; easy rollback if a new prompt is worse.\n"
         "- New tools: one contract (name + input format, read or write, accepts the employee's token, writes findable by key). "
         "New read tools by the team; new write tools get a review.\n"
         "- A thin Python SDK wraps the three calls. No provider-specific code in teams.")

# =====================================================================
# 12. Deep dive 2: DX + failures + trade-offs
# =====================================================================
s = new_slide(12, "Onboarding: what makes it easy, and the real risk", "The real risk is teams going around the gateway, so I'd measure it.")
section_head(s, 0.6, 1.65, 6, "What makes it easy (v1 priorities)")
dx = [("Sandbox", "Fake tools and test data. No real writes possible."),
      ("Clear errors", "\"denied: issues.create needs approval\" beats \"403\"."),
      ("Trace view per run", "Steps, model, tools, rule decisions and cost."),
      ("One golden-path tutorial", "Plus office hours during the pilot.")]
for i, (h, d) in enumerate(dx):
    y = 2.1 + i * 1.18
    box(s, 0.6, y, 6.0, 1.05, LIGHT)
    badge(s, 0.8, y + 0.29, 0.46, str(i + 1), fill=TEAL, color=WHITE)
    text(s, 1.45, y, 5.0, 1.05, [{"t": h, "size": 16, "bold": True, "color": NAVY}, {"t": d, "size": 14}],
         anchor=MSO_ANCHOR.MIDDLE)
box(s, 7.0, 2.1, 5.7, 2.2, RED_SOFT)
text(s, 7.25, 2.15, 5.3, 2.1, [{"t": "Main risk: teams bypass the gateway", "size": 17, "bold": True, "color": RED, "after": 4},
                               {"t": "Because it's slower or limiting. Measure it:", "size": 14, "after": 2}] +
     [{"t": t, "size": 14, "bullet": True, "bullet_color": RED} for t in
      ["Time to first run for a new team", "Latency the gateway adds", "Teams still calling models directly"]],
     anchor=MSO_ANCHOR.MIDDLE)
section_head(s, 7.0, 4.45, 5.7, "Trade-offs", size=16)
for i, (h, d) in enumerate([("Definition file, not team code", "easier to secure; less freedom"),
                            ("One golden path", "do one thing well before every framework"),
                            ("Self-service reads, reviewed writes", "fast where risk is low")]):
    y = 4.9 + i * 0.64
    text(s, 7.0, y, 5.7, 0.58, [{"t": [(h, {"bold": True, "color": NAVY}), (" — " + d, {})], "size": 14}],
         anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: The real risk is teams going around the gateway, so I'd measure it.\n\n"
         "Other failure cases: a definition asks for too many tools -> write tools need review, monthly report of unused tools; "
         "a new prompt version is worse -> CI tests + one-step rollback; breaking API change -> version API and definitions, "
         "support the old version for a fixed period.\n"
         "After the pilot: TypeScript SDK, tools as MCP servers, custom steps inside the gateway's loop if teams need them.")

# =====================================================================
# 13. Trade-offs + open questions
# =====================================================================
s = new_slide(13, "Key trade-offs and open questions", "Here is what I gave up, and what I still need to find out.")
text(s, 0.6, 1.65, 4.0, 0.35, [{"t": "DECISION", "size": 11, "bold": True, "color": MUTED}])
text(s, 4.3, 1.65, 3.0, 0.35, [{"t": "WHAT I GIVE UP", "size": 11, "bold": True, "color": MUTED}])
dec = [("Gateway makes every call", "One more hop per call"),
       ("Gateway runs the loop", "Teams have less freedom"),
       ("Normal database for state", "More own code; revisit a workflow engine if it grows"),
       ("Rule-based model choice", "Not always the cheapest model"),
       ("Metadata-only logs", "Harder debugging")]
for i, (h, d) in enumerate(dec):
    y = 2.0 + i * 0.95
    box(s, 0.6, y, 7.0, 0.83, LIGHT)
    text(s, 0.8, y, 3.4, 0.83, [{"t": h, "size": 15, "bold": True, "color": NAVY}], anchor=MSO_ANCHOR.MIDDLE)
    text(s, 4.3, y, 3.2, 0.83, [{"t": d, "size": 14}], anchor=MSO_ANCHOR.MIDDLE)
section_head(s, 8.0, 1.6, 4.7, "Open questions")
qs = [("Can we search the issue tracker for our write key?", "Tool owners"),
      ("Do all tools accept a user-delegated token?", "Identity team"),
      ("Which data may go to which provider and region?", "Security and legal")]
for i, (q, who) in enumerate(qs):
    y = 2.0 + i * 1.6
    box(s, 8.0, y, 4.7, 1.45, AMBER_SOFT)
    badge(s, 8.18, y + 0.18, 0.42, "?", fill=AMBER, color=NAVY, size=16)
    text(s, 8.75, y + 0.1, 3.8, 1.25, [{"t": q, "size": 15, "bold": True, "after": 3},
                                       {"t": "Ask: " + who, "size": 13, "color": MUTED}], anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: Here is what I gave up, and what I still need to find out.\n\n"
         "More decisions: employee's token vs one powerful gateway account (depends on tools accepting user tokens); "
         "every write approved (more clicks); check-then-retry on timeout (needs searchable keys).\n"
         "More open questions: how long may a run wait for approval (assumed 24 h)? Where can full content be kept for debugging, and how long?\n"
         "Postponed: code changes, background agents, multi-agent, automatic undo, smart routing, TypeScript SDK, MCP tools.")

# =====================================================================
# 14. Delivery
# =====================================================================
s = new_slide(14, "Delivery plan", "Start narrow, prove it is safe, then widen.")
phases = [("Foundations", "Weeks 1–3", "API, run engine, store, one model provider, two read tools, audit log",
           "A read-only agent runs end to end in the sandbox"),
          ("Safe writes", "Weeks 4–7", "Approval flow, tracker idempotency contract, timeout handling, second provider",
           "Zero duplicates in 1,000 fault-injection runs; no blind retry without tracker support"),
          ("Pilot", "Weeks 8–11", "The support agent with one real team, behind a feature flag",
           "Used weekly, no security incidents"),
          ("Second team", "Weeks 12–14", "A different agent, onboarded from docs and SDK only",
           "First sandbox run within a day, no gateway code changes")]
for i, (h, wk, build, done) in enumerate(phases):
    x = 0.6 + i * 3.07
    box(s, x, 1.75, 2.85, 3.1, LIGHT)
    badge(s, x + 0.15, 1.9, 0.42, str(i + 1))
    text(s, x + 0.7, 1.88, 2.1, 0.5, [{"t": h, "size": 16, "bold": True, "color": NAVY},
                                      {"t": wk, "size": 12, "bold": True, "color": MUTED}])
    text(s, x + 0.18, 2.6, 2.55, 1.0, [{"t": build, "size": 14}])
    box(s, x + 0.12, 3.6, 2.61, 1.12, WHITE)
    text(s, x + 0.25, 3.6, 2.4, 1.12, [{"t": "Done when", "size": 12, "bold": True, "color": TEAL},
                                       {"t": done, "size": 13, "bold": True}], anchor=MSO_ANCHOR.MIDDLE)
    if i < 3:
        arrow(s, x + 2.86, 3.3, x + 3.06, 3.3)
box(s, 0.6, 5.1, 4.4, 1.7, AMBER_SOFT)
text(s, 0.8, 5.1, 1.0, 1.7, [{"t": "0", "size": 60, "bold": True, "color": NAVY}], anchor=MSO_ANCHOR.MIDDLE)
text(s, 1.75, 5.1, 3.15, 1.7, [{"t": "duplicate writes", "size": 18, "bold": True},
                               {"t": "the one non-negotiable pilot metric", "size": 14}], anchor=MSO_ANCHOR.MIDDLE)
box(s, 5.25, 5.1, 7.45, 1.7, NAVY)
text(s, 5.5, 5.1, 7.0, 1.7,
     [{"t": "Validated by", "size": 13, "bold": True, "color": AMBER, "after": 3},
      {"t": "unit tests per status change · fault injection (kill workers, time out writes, deliver twice) · "
            "contract tests per tool · security review · each team's tests in CI", "size": 13, "color": WHITE}],
     anchor=MSO_ANCHOR.MIDDLE)
notes(s, "Key line: Start narrow, prove it is safe, then widen.\n\n"
         "Why this order: reads are low-risk, so first; writes are the biggest risk, so proven in a test setting before real users.\n"
         "Pilot metrics: duplicate writes = 0, successful runs rising, approval vs rejection rate, latency added, cost per run, time to first run.\n"
         "Operating: alerts on runs stuck in NEEDS_ATTENTION or waiting too long, error rate per provider and tool, budget, latency. "
         "Business-hours on-call. A retired model in the registry: the router stops picking it and owning teams are alerted.\n\n"
         "Closing: The pilot will show where I'm wrong. The first things I'd watch are duplicate writes, which must stay at zero, "
         "and approval rejections. I'd rather start narrow and safe, and earn the right to widen.")

prs.save(OUT)
print(f"saved {OUT}")
