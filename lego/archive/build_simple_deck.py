from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_THEME_COLOR
from pathlib import Path

OUT = Path(__file__).parent
ppt = Presentation()
ppt.slide_width = Inches(13.333)
ppt.slide_height = Inches(7.5)
blank = ppt.slide_layouts[6]

# A fresh visual system for this deck: warm paper, ink, pine, and a small coral accent.
BG = 'F6F4EF'; INK = '172522'; MUTED = '596964'; GREEN = '176B58'; PALE = 'DCEBE5'
CORAL = 'D86A50'; PEACH = 'F5E3DC'; WHITE = 'FFFFFF'; LINE = 'D8DED9'; LIME = 'C6D879'
NAVY = '263D48'; BLUEPALE = 'E1EAED'; GOLD = 'D6A84F'

def rgb(h): return RGBColor.from_string(h)
def shape(slide, x, y, w, h, fill, radius=True, line=None):
    typ = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(typ, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    s.line.fill.background() if line is None else None
    if line:
        s.line.color.rgb = rgb(line); s.line.width = Pt(1)
    if radius:
        try: s.adjustments[0] = 0.12
        except Exception: pass
    return s

def text(slide, x, y, w, h, value, size=18, color=INK, bold=False, font='Aptos', align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, margin=0.02, italic=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.clear(); tf.word_wrap = True
    tf.margin_left = Inches(margin); tf.margin_right = Inches(margin); tf.margin_top = Inches(margin); tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = value; r.font.name = font; r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic; r.font.color.rgb = rgb(color)
    return box

def line(slide, x1, y1, x2, y2, color=LINE, width=1.5, arrow=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(width)
    return c

def base(title, eyebrow, n, subtitle=None):
    s = ppt.slides.add_slide(blank)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(BG)
    text(s, .62, .34, 8, .25, eyebrow.upper(), 10, GREEN, True)
    text(s, .62, .70, 12.1, .60, title, 29, INK, True)
    if subtitle: text(s, .65, 1.38, 12, .42, subtitle, 14, MUTED)
    line(s, .65, 7.08, 12.68, 7.08, LINE, 1)
    text(s, .66, 7.14, 9.5, .18, 'ENTERPRISE AGENT EXECUTION GATEWAY  /  CASE PROPOSAL', 8, MUTED, True)
    text(s, 12.0, 7.12, .65, .22, f'{n:02d}', 9, GREEN, True, align=PP_ALIGN.RIGHT)
    return s

def pill(slide, x,y,w,label,fill=PALE,color=GREEN):
    shape(slide,x,y,w,.32,fill)
    text(slide,x,y+.015,w,.24,label,9,color,True,align=PP_ALIGN.CENTER,valign=MSO_ANCHOR.MIDDLE,margin=.01)

def card(slide,x,y,w,h,heading,body,accent=GREEN,fill=WHITE,body_size=15):
    shape(slide,x,y,w,h,fill)
    shape(slide,x,y,.07,h,accent,False)
    text(slide,x+.22,y+.18,w-.42,.35,heading,16,INK,True)
    text(slide,x+.22,y+.62,w-.44,h-.75,body,body_size,MUTED)

def numdot(slide,x,y,n,fill=GREEN):
    d=slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(.36), Inches(.36))
    d.fill.solid(); d.fill.fore_color.rgb=rgb(fill); d.line.fill.background()
    text(slide,x,y+.005,.36,.30,str(n),12,WHITE,True,align=PP_ALIGN.CENTER,valign=MSO_ANCHOR.MIDDLE,margin=0)

# 1 — Opening proposition
s=ppt.slides.add_slide(blank); s.background.fill.solid(); s.background.fill.fore_color.rgb=rgb(INK)
shape(s,8.05,0,5.3,7.5,GREEN,False)
# simple gateway motif, drawn from scratch
for i,(yy,ww,col) in enumerate([(1.20,3.25,PALE),(2.05,2.72,LIME),(2.90,2.18,WHITE)]):
    shape(s,8.76+(3.25-ww)/2,yy,ww,.53,col)
shape(s,9.46,3.75,1.85,1.45,INK)
for xx in [8.55,11.28]:
    d=s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(xx), Inches(4.0), Inches(.44), Inches(.44)); d.fill.solid(); d.fill.fore_color.rgb=rgb(CORAL); d.line.fill.background()
line(s,8.99,4.22,9.48,4.22,WHITE,2,True); line(s,11.30,4.22,11.72,4.22,WHITE,2,True)
text(s,.75,.70,6.6,.32,'CASE PROPOSAL  /  AI ENGINEER',11,LIME,True)
text(s,.75,1.65,6.7,1.55,'One gateway.\nSafer agent work.',38,WHITE,True)
text(s,.79,4.02,6.55,.85,'A small first release that puts identity, approvals and recovery in one controlled path.',21,'E3EBE7')
text(s,.79,6.35,6,.35,'Enterprise Agent Execution Gateway',13,WHITE,True)
text(s,12.05,7.12,.6,.22,'01',9,WHITE,True,align=PP_ALIGN.RIGHT)

# 2 — Problem
s=base('Teams keep rebuilding the same plumbing','01  /  WHY A SHARED GATEWAY',2,'The experimentation is useful. The repeated infrastructure creates uneven controls and operational risk.')
for i,(x,name,detail) in enumerate([(0.8,'TEAM A','model + tools + auth'),(4.85,'TEAM B','different retries + logs'),(8.9,'TEAM C','another connector stack')]):
    shape(s,x,2.30,3.35,1.48,WHITE)
    pill(s,x+.22,2.52,1.05,name)
    text(s,x+.22,3.00,2.92,.50,detail,15,INK,True)
    line(s,x+1.67,3.80,x+1.67,4.36,LINE,2,True)
shape(s,1.28,4.54,10.70,1.32,PALE)
text(s,1.63,4.78,9.98,.42,'SHARED GATEWAY',22,GREEN,True,align=PP_ALIGN.CENTER)
text(s,1.58,5.28,10.05,.32,'one execution path  ·  consistent safeguards  ·  visible operations',14,INK,align=PP_ALIGN.CENTER)
text(s,.85,6.24,11.7,.42,'Design aim: teams focus on their agent’s job; the platform owns the risky common parts.',17,INK,True,align=PP_ALIGN.CENTER)

# 3 — Scope / assumptions
s=base('Start with one employee and one safe write','02  /  V1 BOUNDARY',3,'A deliberately small pilot gives the team a real end-to-end workflow to prove.')
card(s,.8,2.05,3.78,2.2,'WHO','One authenticated employee starts each run. SSO already exists.',GREEN)
card(s,4.78,2.05,3.78,2.2,'WHAT','Read docs and issues; prepare an issue proposal.',NAVY)
card(s,8.76,2.05,3.78,2.2,'WRITE','Create issue is the only v1 write. Every write needs approval.',CORAL)
shape(s,.8,4.72,11.74,1.45,PEACH)
text(s,1.08,4.95,2.25,.32,'DEFER FOR NOW',11,CORAL,True)
text(s,3.28,4.91,8.84,.78,'Code changes, unattended runs and multiple agents wait until the first write path is safe.',18,INK,True,valign=MSO_ANCHOR.MIDDLE)
text(s,.9,6.40,11.5,.30,'Assumption to validate: enterprise tools accept a delegated employee token and enforce that person’s permissions.',13,MUTED,italic=True)

# 4 — Architecture
s=base('Put the gateway in the path of every action','03  /  THE DESIGN',4,'Teams register intent; the gateway owns execution and policy enforcement.')
# left
shape(s,.72,2.10,2.22,3.60,WHITE); pill(s,.96,2.32,1.52,'PRODUCT TEAM')
text(s,.98,2.92,1.70,.70,'Team app',19,INK,True,align=PP_ALIGN.CENTER)
text(s,1.02,3.77,1.62,1.30,'Agent definition\nprompt · tools\nlimits',14,MUTED,align=PP_ALIGN.CENTER)
# gateway body
shape(s,3.36,1.91,6.30,4.00,PALE)
text(s,3.70,2.12,5.62,.35,'EXECUTION GATEWAY',12,GREEN,True,align=PP_ALIGN.CENTER)
for x,y,w,h,t,b in [(3.68,2.72,2.52,1.04,'API + identity','start · approve'),(6.39,2.72,2.90,1.04,'Run engine + store','steps · pause · resume'),(3.68,4.05,2.52,1.20,'Model router','approved registry'),(6.39,4.05,2.90,1.20,'Tool runner','policy · approval · keys')]:
    shape(s,x,y,w,h,WHITE); text(s,x+.12,y+.14,w-.24,.28,t,14,INK,True,align=PP_ALIGN.CENTER); text(s,x+.13,y+.55,w-.26,.32,b,11,MUTED,align=PP_ALIGN.CENTER)
# right endpoints
shape(s,10.04,2.10,2.55,3.60,WHITE); pill(s,10.36,2.32,1.88,'APPROVED SYSTEMS',BLUEPALE,NAVY)
text(s,10.31,2.98,2.03,2.1,'Model registry\nModel providers\nDocs + issue tracker',15,INK,True,align=PP_ALIGN.CENTER,valign=MSO_ANCHOR.MIDDLE)
line(s,2.95,3.86,3.35,3.86,GREEN,2,True); line(s,9.68,3.86,10.02,3.86,GREEN,2,True)
shape(s,3.65,6.22,5.70,.46,INK); text(s,3.75,6.28,5.50,.26,'RUN STATE  +  AUDIT METADATA  +  COST',11,WHITE,True,align=PP_ALIGN.CENTER)

# 5 — Runtime
s=base('A run is a sequence of saved decisions','04  /  HOW IT WORKS',5,'Persist the run so a pause, restart or handoff does not lose its place.')
steps=[('1','Start','employee + goal'),('2','Choose','approved model'),('3','Read','as employee'),('4','Propose','save exact action'),('5','Approve','fresh identity'),('6','Write','record outcome')]
xs=[.76,2.86,4.96,7.06,9.16,11.26]
for i,(n,h,bod) in enumerate(steps):
    x=xs[i]
    numdot(s,x+.48,2.30,n, CORAL if n=='5' else GREEN)
    if i<5: line(s,x+.92,2.48,xs[i+1]+.30,2.48,LINE,2,True)
    text(s,x,2.92,1.75,.34,h,15,INK,True,align=PP_ALIGN.CENTER)
    text(s,x-.02,3.42,1.80,.68,bod,12,MUTED,align=PP_ALIGN.CENTER)
shape(s,1.02,4.58,11.24,1.00,PALE)
text(s,1.28,4.84,10.72,.44,'At each step: persist status, version, inputs needed to resume, and the result or reason for stopping.',16,GREEN,True,align=PP_ALIGN.CENTER)
text(s,1.16,5.91,10.98,.65,'While waiting for approval, no worker stays occupied. The durable run record is the source of truth.',15,INK,align=PP_ALIGN.CENTER)

# 6 — Models and controls
s=base('Select models by policy, not by guesswork','05  /  ROUTING + GOVERNANCE',6,'The registry is the gate; the router applies the run’s requirements to eligible models.')
shape(s,.86,2.14,5.34,3.56,WHITE); text(s,1.18,2.42,4.66,.36,'ELIGIBILITY CHECKS',15,GREEN,True)
checks=['Active and approved','Capabilities fit the task','Data and region are allowed','Cost, latency and context fit limits']
for j,v in enumerate(checks):
    d=s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1.20), Inches(3.02+j*.56), Inches(.20), Inches(.20)); d.fill.solid(); d.fill.fore_color.rgb=rgb(GREEN); d.line.fill.background()
    text(s,1.56,2.98+j*.56,4.20,.30,v,14,INK)
shape(s,6.56,2.14,5.90,3.56,BLUEPALE); text(s,6.91,2.42,5.12,.36,'RECORD FOR EACH RUN',15,NAVY,True)
for j,v in enumerate(['who + agent version','model + tool versions','policy and approval decision','cost + latency + quality feedback']):
    text(s,6.96,3.00+j*.56,4.94,.31,'•  '+v,14,INK)
shape(s,1.30,6.02,10.72,.54,INK); text(s,1.45,6.11,10.42,.30,'Logs keep metadata. Any retained content lives separately with access limits and a retention period.',12,WHITE,True,align=PP_ALIGN.CENTER)

# 7 — Deep dive reliability/idempotency
s=base('Deep dive 1  /  A timeout is an unknown outcome','06  /  RELIABILITY + IDEMPOTENCY',7,'Never infer “nothing happened” from a missing response.')
# timeline
cols=[(1.0,'PREPARE','save action +\nunique key',GREEN),(4.12,'CALL','send once to\nthe issue tool',NAVY),(7.24,'TIMEOUT','mark outcome\nUNKNOWN',CORAL),(10.36,'RECONCILE','look up the\nsame key',GREEN)]
for i,(x,h,b,c) in enumerate(cols):
    shape(s,x,2.22,2.28,1.54,WHITE)
    pill(s,x+.20,2.43,.62,f'{i+1}',PEACH if c==CORAL else PALE,c)
    text(s,x+.20,2.88,1.88,.27,h,13,INK,True,align=PP_ALIGN.CENTER)
    text(s,x+.15,3.23,1.98,.47,b,11,MUTED,align=PP_ALIGN.CENTER)
    if i<3: line(s,x+2.30,2.98,cols[i+1][0]-.10,2.98,LINE,2,True)
# outcomes
card(s,.95,4.30,3.70,1.42,'FOUND','Record success; continue.',GREEN,PALE,13)
card(s,4.82,4.30,3.70,1.42,'DEFINITIVELY ABSENT','Retry only if the target enforces that same key.',GOLD,WHITE,12)
card(s,8.69,4.30,3.70,1.42,'STILL UNCLEAR','Stop for reconciliation. Do not blindly retry.',CORAL,PEACH,13)
text(s,1.10,6.13,11.05,.43,'Design gate: if a tool cannot prove absence or deduplicate by key, v1 does not auto-retry that write.',14,INK,True,align=PP_ALIGN.CENTER)

# 8 — Deep dive identity propagation
s=base('Deep dive 2  /  Permissions travel with the employee','07  /  IDENTITY PROPAGATION',8,'The model proposes actions; identity and authorization come from the gateway and the target tool.')
shape(s,.92,2.08,5.56,3.72,PALE); pill(s,1.20,2.32,1.48,'USER DELEGATED')
text(s,1.22,2.94,4.86,.44,'Read and write user data',19,INK,True)
text(s,1.26,3.62,4.73,1.48,'Employee token goes to docs and issue tools.\n\nEach target checks the employee’s current permissions.',15,MUTED)
shape(s,6.82,2.08,5.56,3.72,BLUEPALE); pill(s,7.10,2.32,1.70,'WORKLOAD ID')
text(s,7.12,2.94,4.86,.44,'Run the platform',19,INK,True)
text(s,7.16,3.62,4.73,1.48,'Use for model APIs, run storage, audit and scheduled checks.\n\nNo broad access to employee documents or issues.',15,MUTED)
shape(s,1.65,6.14,10.04,.47,INK); text(s,1.78,6.20,9.78,.27,'On resume: verify the approver, obtain fresh user authorization, then re-check access.',12,WHITE,True,align=PP_ALIGN.CENTER)

# 9 — Onboarding
s=base('Make the safe path the easiest path','08  /  ONBOARDING',9,'A team should reach a first sandbox run without waiting for gateway code changes.')
steps=[('DEFINE','agent, prompt,\nmodel needs, tools'),('SANDBOX','fake tools;\nno real writes'),('CHECK','sample tasks +\ntool contracts'),('RELEASE','read tools self-serve;\nwrite tools reviewed')]
for i,(h,b) in enumerate(steps):
    x=.90+i*3.10
    shape(s,x,2.62,2.66,2.10,WHITE)
    pill(s,x+.20,2.86,.52,str(i+1))
    text(s,x+.19,3.40,2.24,.31,h,14,INK,True,align=PP_ALIGN.CENTER)
    text(s,x+.18,3.88,2.28,.58,b,12,MUTED,align=PP_ALIGN.CENTER)
    if i<3: line(s,x+2.68,3.68,x+3.02,3.68,GREEN,2,True)
text(s,1.10,5.38,11.0,.44,'One versioned definition describes what the agent needs; the gateway supplies the execution controls.',16,GREEN,True,align=PP_ALIGN.CENTER)
text(s,1.10,6.13,11.0,.30,'Pilot target: a new team’s first sandbox run within one working day.',13,MUTED,italic=True,align=PP_ALIGN.CENTER)

# 10 — Operations
s=base('Operate the gateway as a product','09  /  OBSERVABILITY',10,'Give platform operators and agent owners the signals to find problems early.')
card(s,.85,2.12,3.76,2.14,'HEALTH','Run completion and stuck-run alerts\nModel and tool error rates\nGateway latency',GREEN,WHITE,13)
card(s,4.79,2.12,3.76,2.14,'SAFETY','Duplicate-write count\nApproval and rejection rate\nPermission-denied events',CORAL,WHITE,13)
card(s,8.73,2.12,3.76,2.14,'COST + QUALITY','Cost per run and team\nUser outcome feedback\nEvaluation set by agent version',NAVY,WHITE,13)
shape(s,.94,4.77,11.47,1.18,INK)
text(s,1.25,5.02,10.84,.62,'Metadata by default. Protect content separately, restrict access, and agree retention before the pilot.',17,WHITE,True,align=PP_ALIGN.CENTER,valign=MSO_ANCHOR.MIDDLE)

# 11 — Choices and questions
s=base('Be clear about what v1 gives up','10  /  TRADE-OFFS',11,'A first production version should be explainable, operable and safe to change.')
card(s,.86,2.06,5.60,1.36,'ALL WRITES REQUIRE APPROVAL','More friction; consistent safety while evidence is limited.',CORAL,WHITE,13)
card(s,6.80,2.06,5.60,1.36,'DATABASE CHECKPOINTS','Less new infrastructure; revisit a workflow engine if state grows complex.',GREEN,WHITE,13)
card(s,.86,3.70,5.60,1.36,'ONE WRITE TYPE','Prove issue creation first; add code changes after the same controls work.',NAVY,WHITE,13)
card(s,6.80,3.70,5.60,1.36,'RULE-BASED ROUTING','Auditable choices now; optimize with observed pilot data later.',GOLD,WHITE,13)
text(s,1.03,5.48,2.45,.30,'QUESTIONS TO CLOSE',11,GREEN,True)
text(s,3.30,5.42,8.85,.62,'Can tools deduplicate keys?  •  Which regions may process each data class?  •  What content retention is allowed?',13,INK,True)

# 12 — Delivery / close
s=base('Prove the risky part before widening','11  /  DELIVERY',12,'A staged rollout makes the safety claim measurable.')
phases=[('01','FOUNDATIONS','read-only sandbox'),('02','SAFE WRITES','fault-inject timeouts'),('03','PILOT','one real team'),('04','WIDEN','onboard team two')]
for i,(n,h,b) in enumerate(phases):
    x=.86+i*3.14
    shape(s,x,2.36,2.70,1.74,PALE if i<2 else (PEACH if i==2 else BLUEPALE))
    text(s,x+.19,2.56,.48,.36,n,16,GREEN if i!=2 else CORAL,True)
    text(s,x+.19,3.06,2.34,.30,h,13,INK,True)
    text(s,x+.19,3.50,2.34,.35,b,11,MUTED)
    if i<3: line(s,x+2.72,3.19,x+3.03,3.19,LINE,2,True)
shape(s,1.00,4.72,11.35,.84,INK)
text(s,1.21,4.94,10.93,.38,'EXIT CHECKS:  0 duplicate writes in injected failures  ·  permissions hold  ·  team two onboards in a day',13,WHITE,True,align=PP_ALIGN.CENTER)
text(s,1.15,5.98,11.02,.54,'Start narrow. Learn from real use. Expand only when the evidence supports it.',19,GREEN,True,align=PP_ALIGN.CENTER)

ppt.core_properties.title = 'One Gateway. Safer Agent Work.'
ppt.core_properties.subject = 'Fresh case proposal for an Enterprise Agent Execution Gateway'
ppt.core_properties.author = 'Case proposal'
ppt.core_properties.keywords = 'agent gateway, architecture, reliability, identity'
outfile=OUT/'Agent-Execution-Gateway-simple.pptx'
ppt.save(outfile)
print(outfile)


