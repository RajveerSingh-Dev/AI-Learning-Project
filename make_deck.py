from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE,MSO_CONNECTOR
from pptx.enum.dml import MSO_THEME_COLOR
from PIL import Image
from pathlib import Path

OUT=Path('/home/user/chronoapk/ChronoAPK_HackDefend26.pptx')
IMG=Path('/home/user/uploads')
prs=Presentation(); prs.slide_width= Inches(13.333); prs.slide_height= Inches(7.5)
blank=prs.slide_layouts[6]
BG='081321'; PANEL='111F31'; PANEL2='14283C'; LINE='29405A'; WHITE='EAF2FA'; MUTED='9DB0C4'; TEAL='5ADDB8'; BLUE='61B7FF'; ORANGE='FFB15E'; RED='FF697D'; PURPLE='B29AFF'; NAVY='0D1B2D'
def rgb(h): return RGBColor.from_string(h)
def rect(s,x,y,w,h,fill=PANEL,line=None,r=0.12):
 sh=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)); sh.fill.solid(); sh.fill.fore_color.rgb=rgb(fill); sh.line.color.rgb=rgb(line or fill); sh.adjustments[0]=r; return sh
def text(s,x,y,w,h,txt,size=14,color=WHITE,bold=False,font='Aptos',align=None,margin=.03):
 box=s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf=box.text_frame; tf.clear(); tf.word_wrap=True; tf.margin_left=Inches(margin);tf.margin_right=Inches(margin);tf.margin_top=Inches(margin);tf.margin_bottom=Inches(margin)
 p=tf.paragraphs[0];p.text=txt;p.font.name=font;p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=rgb(color)
 if align is not None:p.alignment=align
 return box
def base(title,kicker='CHRONOAPK  /  HACKDEFEND’26',num=None):
 s=prs.slides.add_slide(blank);s.background.fill.solid();s.background.fill.fore_color.rgb=rgb(BG)
 # top accent and footer
 top=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0, Inches(13.333), Inches(.055));top.fill.solid();top.fill.fore_color.rgb=rgb(TEAL);top.line.fill.background()
 text(s,.52,.23,8,.25,kicker,9,MUTED,True,'Aptos Mono')
 text(s,.52,.59,12,.54,title,26,WHITE,True)
 text(s,.52,7.18,8,.18,'NEXTGEN BUILDERS  •  MOBILE FORENSICS • LOCAL-FIRST ANALYSIS',8,'71869B',False,'Aptos Mono')
 if num: text(s,12.25,7.14,.55,.22,f'{num:02d}',9,'71869B',False,'Aptos Mono',PP_ALIGN.RIGHT)
 return s
def label(s,x,y,w,txt,col=TEAL): text(s,x,y,w,.22,txt.upper(),9,col,True,'Aptos Mono')
def bullet(s,x,y,w,txt,size=13,color=WHITE,dot=TEAL):
 (lambda sh: (sh.fill.solid(), setattr(sh.fill.fore_color,'rgb',rgb(dot))))(s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y+.105), Inches(.07), Inches(.07)))
 text(s,x+.18,y,w-.18,.48,txt,size,color)
def connector(s,x1,y1,x2,y2,col=LINE,width=2):
 sh=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2));sh.line.color.rgb=rgb(col);sh.line.width=Pt(width)
def image_cover(s,path,x,y,w,h):
 im=Image.open(path); iw,ih=im.size; target=w/h; ratio=iw/ih
 if ratio>target:
  crop=(1-target/ratio)/2; pic=s.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w),height=Inches(h)); pic.crop_left=crop;pic.crop_right=crop
 else:
  crop=(1-ratio/target)/2; pic=s.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w),height=Inches(h)); pic.crop_top=crop;pic.crop_bottom=crop
 return pic
def image_fit(s,path,x,y,w,h):
 im=Image.open(path);iw,ih=im.size; scale=min(w/iw,h/ih);ww=iw*scale;hh=ih*scale
 return s.shapes.add_picture(str(path), Inches(x+(w-ww)/2), Inches(y+(h-hh)/2), width=Inches(ww),height=Inches(hh))
def pill(s,x,y,w,txt,color=TEAL):
 rect(s,x,y,w,.31,'18352F','275C4F',.3);text(s,x+.06,y+.045,w-.12,.2,txt,8,color,True,'Aptos Mono',PP_ALIGN.CENTER)

# 1 Cover
s=prs.slides.add_slide(blank);s.background.fill.solid();s.background.fill.fore_color.rgb=rgb(BG)
top=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0, Inches(13.333), Inches(.07));top.fill.solid();top.fill.fore_color.rgb=rgb(TEAL);top.line.fill.background()
# decorative hub diagram right
for x,y,d,c in [(10.1,2.9,.4,TEAL),(11.1,1.9,.22,BLUE),(11.8,3.0,.22,BLUE),(10.8,4.1,.22,BLUE),(12.1,4.2,.24,RED),(9.25,2.0,.22,ORANGE),(9.2,4.0,.2,PURPLE)]:
 connector(s,10.3,3.1,x+d/2,y+d/2,'29485C',1.4); sh=s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d));sh.fill.solid();sh.fill.fore_color.rgb=rgb(c);sh.line.color.rgb=rgb(c)
label(s,.72,.62,5,'HACKDEFEND’26  •  PROBLEM STATEMENT 02',TEAL)
text(s,.72,1.24,7.3,1.65,'CHRONOAPK',38,WHITE,True)
text(s,.74,2.25,7.2,1.1,'Mobile Evidence Timeline +\nAPK & C2 Investigation',25,TEAL,True)
text(s,.75,3.65,6.8,.8,'Turn APK artifacts and scattered device logs into an explainable, UTC-ordered investigation story.',16,MUTED)
rect(s,.75,5.1,5.6,.94,PANEL,LINE);label(s,1.0,5.28,2,'TEAM',MUTED);text(s,1.0,5.56,3.9,.28,'NEXTGEN BUILDERS',16,WHITE,True);text(s,4.48,5.54,1.6,.3,'4 MEMBERS',10,TEAL,True,'Aptos Mono',PP_ALIGN.RIGHT)
text(s,.75,6.55,7,.3,'I.K. Gujral Punjab Technical University  •  Department of CSE',11,MUTED)
text(s,9.0,6.62,3.6,.25,'SECURE  •  TRACE  •  EXPLAIN',9,'7890A7',True,'Aptos Mono',PP_ALIGN.RIGHT)

# 2 problem
s=base('The investigation gap: artifacts are fragmented',num=2)
label(s,.65,1.45,5,'PROBLEM STATEMENT')
text(s,.65,1.8,5.15,1.25,'Mobile evidence is spread across app packages, permissions, certificates, network traces and device logs.',20,WHITE,True)
text(s,.65,3.23,5.0,.83,'Investigators need a common timeline and a defensible way to connect suspicious app capabilities to observed behavior.',14,MUTED)
# three problem tiles
for i,(head,desc,col) in enumerate([('STATIC BLIND SPOT','APK clues are scattered through manifest, strings and signing metadata.',BLUE),('TIME FRAGMENTATION','Install, permission, process and network events arrive in different formats.',ORANGE),('IOC CONTEXT GAP','An embedded domain matters more when device evidence shows a matching connection.',RED)]):
 x=6.18+i*2.25;rect(s,x,1.62,2.0,2.35,PANEL,LINE);(lambda sh: (sh.fill.solid(), setattr(sh.fill.fore_color,'rgb',rgb(col))))(s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x+.16), Inches(1.83), Inches(.34), Inches(.34)));text(s,x+.2,2.36,1.65,.5,head,10,col,True,'Aptos Mono');text(s,x+.2,2.95,1.62,.82,desc,11,WHITE)
# synthesis strip
rect(s,.65,4.52,11.95,1.55,'112C3D','285145');label(s,.92,4.78,3.2,'CHRONOAPK RESPONSE',TEAL);text(s,.92,5.12,11.2,.55,'A local dual-engine workflow: inspect APK indicators + normalize evidence → correlate by package, IOC and time → show the chain with evidence context.',16,WHITE,True)

# 3 solution overview
s=base('One workflow, two evidence engines',num=3)
label(s,.7,1.4,4,'END-TO-END INVESTIGATION FLOW')
items=[('01','INGEST','APK • JSON • CSV • logcat',BLUE),('02','EXTRACT','Manifest clues • IOCs • hash',PURPLE),('03','NORMALIZE','Typed events • UTC timeline',ORANGE),('04','CORRELATE','Package • IOC • 10-min window',TEAL),('05','REPORT','Graph • chains • case export',RED)]
for i,(n,h,d,c) in enumerate(items):
 x=.72+i*2.48;rect(s,x,2.0,2.12,1.5,PANEL,LINE);pill(s,x+.16,2.17,.45,n,c);text(s,x+.16,2.65,1.8,.3,h,13,c,True);text(s,x+.16,3.03,1.8,.4,d,10,MUTED)
 if i<4: connector(s,x+2.12,2.75,x+2.43,2.75,TEAL,2); text(s,x+2.17,2.53,.2,.25,'›',19,TEAL,True)
# two engine visual
rect(s,.72,4.15,5.68,1.78,'10243A','284661');label(s,1.0,4.4,2,'APK STATIC ENGINE',BLUE);text(s,1.0,4.76,4.9,.75,'Permissions + APIs + domains/IPs + certificate boundary + deterministic risk rules',14,WHITE,True)
rect(s,6.72,4.15,5.68,1.78,'102C2D','2B594F');label(s,7.0,4.4,2.2,'TIMELINE ENGINE',TEAL);text(s,7.0,4.76,4.9,.75,'Parse logs → schema mapping → UTC ordering → severity and IOC correlation',14,WHITE,True)
connector(s,6.4,5.03,6.72,5.03,TEAL,3)
text(s,.76,6.38,11.7,.32,'KEY DESIGN CHOICE   Evidence matching is deterministic and auditable; no opaque “AI verdict” or required paid lookup.',11,MUTED,True)

# 4 architecture
s=base('Technical architecture: local-first by design',num=4)
# left stack
for y,title,sub,col in [(1.55,'React + Vite UI','4 views · upload · graph · case workspace',TEAL),(2.65,'FastAPI REST API','validation · upload handling · route orchestration',BLUE),(3.75,'Analysis modules','ZIP/string parser · timeline normalizer · correlator · scorer',PURPLE),(4.85,'SQLite case store','cases · IOCs · timeline events · correlations',ORANGE)]:
 rect(s,.7,y,5.2,.78,PANEL,LINE);text(s,.95,y+.12,2.25,.27,title,14,col,True);text(s,3.05,y+.17,2.55,.4,sub,10,MUTED)
 if y<4.8:connector(s,3.3,y+.79,3.3,y+1.07,'3A5B72',2)
# right security boundary
rect(s,6.55,1.56,5.95,4.48,'0E2630','2A6557');label(s,6.9,1.9,4,'TRUST / DATA BOUNDARY',TEAL)
for j,t in enumerate(['Uploaded APK/logs stay on local service','SHA-256 fingerprint added at ingest','No sample execution / no paid threat-intel API','Exportable report contains case integrity hash']):bullet(s,6.95,2.48+j*.72,5.0,t,12,WHITE,TEAL)
rect(s,6.95,5.45,5.1,.38,'13372F','286153');text(s,7.1,5.52,4.8,.2,'OFFLINE-FRIENDLY  •  EXPLAINABLE  •  REVIEWABLE',9,TEAL,True,'Aptos Mono',PP_ALIGN.CENTER)
text(s,.75,6.44,11,.32,'Stack: Python 3.11+ · FastAPI · Pydantic upload endpoints · SQLite · React · Vite · Lucide · react-force-graph-2d',11,MUTED)

# 5 apk inspection
s=base('APK triage: turn package clues into explainable risk',num=5)
img=IMG/'Screenshot 2026-12-19 204159.png';image_cover(s,img,.65,1.45,7.15,4.85)
rect(s,8.05,1.48,4.55,4.82,PANEL,LINE);label(s,8.35,1.78,3,'WHAT THE ENGINE EXTRACTS',BLUE)
for i,t in enumerate(['ZIP entry strings and readable resources','Androguard metadata + binary manifest when parser succeeds','DEX inventory + method references and indicator context','Permissions, boot hints, signer certificate + fingerprint','Embedded URL / domain / IPv4 + BD-001 / BD-002 leads','Rule-based score; parser warnings for partial analysis']):bullet(s,8.36,2.2+i*.56,3.95,t,11,WHITE,BLUE)
text(s,.7,6.52,11.9,.34,'SCORING MODEL   Weighted rules (0–100): sensitive capability combinations, persistence, dynamic loading, direct endpoints; correlated IOC contact adds a capped signal.',11,MUTED)

# 6 timeline
s=base('Evidence timeline: normalize, order, inspect',num=6)
img=IMG/'Screenshot 2026-12-19 204149.png';image_cover(s,img,.65,1.43,7.2,4.7)
rect(s,8.05,1.48,4.55,4.72,PANEL,LINE);label(s,8.35,1.78,2.8,'NORMALIZED EVENT',TEAL)
text(s,8.35,2.13,3.9,1.03,'id · original + UTC timestamp\nsource · actor · target · severity\nraw_line · source_ref · duplicate flag',14,WHITE,True,'Aptos Mono')
label(s,8.35,3.48,2.4,'INPUTS',ORANGE)
for i,t in enumerate(['JSON event exports','CSV tables','Timestamped TXT / logcat']):bullet(s,8.37,3.86+i*.5,3.6,t,11,WHITE,ORANGE)
rect(s,8.35,5.47,3.85,.42,'19352F','2D5D50');text(s,8.48,5.56,3.6,.21,'SORTED CHRONOLOGICALLY IN UTC',9,TEAL,True,'Aptos Mono',PP_ALIGN.CENTER)
text(s,.72,6.43,11.85,.38,'TIMESTAMP GAPS: kept in unsequenced review bucket. Exact duplicates are flagged, retained, and linked; naive timestamps are labeled as UTC assumptions.',10,MUTED)

# 7 correlation scenario
s=base('Correlation: reconstruct the “what happened next?” chain',num=7)
label(s,.72,1.42,4,'SYNTHETIC DEMO SCENARIO  •  NOT REAL MALWARE')
# timeline nodes
xs=[.85,3.2,5.55,7.9,10.25]; labels=[('T+00','APK installed','com.example.syncservice',BLUE),('T+01','Permission granted','READ_SMS',ORANGE),('T+02','Process started','same package',PURPLE),('T+04','DNS lookup','telemetry.sync-update.example',TEAL),('T+05','HTTP connection','198.51.100.42',RED)]
for i,(time,head,desc,col) in enumerate(labels):
 x=xs[i]; connector(s,x+.3,2.73,x+2.35,2.73,'375069',2) if i<4 else None
 sh=s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x+.05), Inches(2.47), Inches(.5), Inches(.5));sh.fill.solid();sh.fill.fore_color.rgb=rgb(col);sh.line.color.rgb=rgb(col)
 text(s,x,2.0,1.4,.23,time,10,col,True,'Aptos Mono');text(s,x,3.12,2.0,.45,head,12,WHITE,True);text(s,x,3.62,2.1,.56,desc,10,MUTED)
# rule box
rect(s,.75,4.72,11.85,1.23,'112A38','285344');label(s,1.0,4.92,2.7,'CORRELATION RULE',TEAL);text(s,1.0,5.28,10.9,.42,'Install anchor → network event matches an embedded IOC within 10 minutes → highlight events + emit attack-chain explanation.',14,WHITE,True)
text(s,.78,6.32,11.7,.35,'Synthetic indicators use reserved `.example` and TEST-NET IP space (198.51.100.0/24). They are illustrative only.',10,MUTED)

# 8 graph
s=base('Infrastructure graph: see relationships, not just indicators',num=8)
img=IMG/'Screenshot 2026-12-19 204221.png';image_cover(s,img,.65,1.43,7.3,4.85)
rect(s,8.15,1.48,4.45,4.83,PANEL,LINE);label(s,8.45,1.78,3.6,'NODE TYPES',PURPLE)
for i,(title,col,edge) in enumerate([('APK',TEAL,'CONTAINS_IOC'),('Certificate',PURPLE,'SIGNED_BY'),('Domain / IP',BLUE,'CONTACTED_AT'),('Permission',ORANGE,'REQUESTS'),('Observed event',RED,'CORRELATED')]):
 y=2.2+i*.62;sh=s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(8.48), Inches(y+.05), Inches(.15), Inches(.15));sh.fill.solid();sh.fill.fore_color.rgb=rgb(col);text(s,8.75,y,1.55,.26,title,11,WHITE,True);text(s,10.25,y,1.9,.26,edge,9,MUTED,False,'Aptos Mono')
text(s,.72,6.52,11.7,.3,'Graph nodes and edges are generated from case facts; select a node in the app to inspect its type and linked evidence.',11,MUTED)

# 9 case & reports
s=base('Case workflow: preserve context and produce a handoff',num=9)
# left progression
stages=[('1','Create / seed case','Case ID + timestamp'),('2','Ingest evidence','Filename + SHA-256'),('3','Analyze + correlate','Events + IOCs + chains'),('4','Export findings','JSON + Markdown + HTML')]
for i,(n,h,d) in enumerate(stages):
 y=1.55+i*1.15;rect(s,.75,y,5.8,.88,PANEL,LINE);pill(s,.98,y+.18,.42,n,TEAL);text(s,1.55,y+.12,2.35,.26,h,13,WHITE,True);text(s,4.05,y+.19,2.2,.28,d,10,MUTED)
 if i<3:connector(s,1.19,y+.88,1.19,y+1.12,TEAL,1.7)
rect(s,7.05,1.58,5.55,4.75,'0E2630','285344');label(s,7.4,1.92,3,'CHAIN OF CUSTODY',TEAL)
text(s,7.4,2.38,4.6,.74,'Reports include a SHA-256 hash over the exported case payload.',16,WHITE,True)
for i,t in enumerate(['Original APK byte hash retained in case metadata','UTC event order and raw evidence line preserved','Correlation explanation lists matching rule and evidence IDs','JSON for automation; Markdown / HTML for human review']):bullet(s,7.43,3.42+i*.53,4.55,t,11,WHITE,TEAL)
text(s,.8,6.45,11.8,.3,'Forensic caution: preserve originals and acquisition metadata independently; this demo is an analysis aid, not a certified evidence acquisition tool.',10,MUTED)

# 10 tech implementation
s=base('Build details: modular and transparent',num=10)
cols=[(.72,'BACKEND',BLUE,['FastAPI routes: APK / timeline / correlate / cases','Parser: Androguard + ZIP/string fallback (non-executing)','Rule scorer: explicit weighted hits, capped 0–100','SQLite tables: cases, IOCs, events, correlations']), (4.88,'FRONTEND',TEAL,['React + Vite single-page investigation UI','Overview · Timeline · APK Inspector · C2 Graph','Search/filter timeline; raw-event inspection drawer','Force-directed node-link graph']), (9.04,'OPERATIONS',ORANGE,['Local API + frontend dev proxy','Python + Node setup in project README','Mock synthetic fixture for zero-setup demo','No paid API / optional intel enrichment off'])]
for x,head,col,items in cols:
 rect(s,x,1.55,3.55,4.64,PANEL,LINE);label(s,x+.25,1.86,2,col and head,col)
 for i,t in enumerate(items):bullet(s,x+.27,2.38+i*.83,3.0,t,11,WHITE,col)
rect(s,.75,6.45,11.85,.38,'15293B','2A4053');text(s,.92,6.54,11.5,.18,'Design principle: every score is explainable; uncertain parsing is reported as unavailable instead of fabricated.',10,MUTED,True,'Aptos Mono',PP_ALIGN.CENTER)

# 11 team & event
s=base('Team NextGen Builders',num=11)
label(s,.75,1.42,3,'HACKDEFEND’26  •  MOBILE DEVICE SECURITY',TEAL)
# four name cards
members=[('Rajveer Singh','TEAM LEADER',TEAL),('Srishti','TEAM MEMBER',BLUE),('Vishavjit Singh','TEAM MEMBER',PURPLE),('Simran','TEAM MEMBER',ORANGE)]
for i,(name,role,col) in enumerate(members):
 x=.75+i*3.02;rect(s,x,2.05,2.72,1.35,PANEL,LINE);sh=s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x+.17), Inches(2.28), Inches(.42), Inches(.42));sh.fill.solid();sh.fill.fore_color.rgb=rgb(col);text(s,x+.74,2.23,1.8,.32,name,13,WHITE,True);text(s,x+.74,2.64,1.8,.24,role,8,col,True,'Aptos Mono')
rect(s,.75,3.88,7.1,2.15,'11263A','29465B');label(s,1.03,4.15,3,'EVENT CONTEXT',BLUE);text(s,1.03,4.55,6.2,.43,'HackDefend’26  •  11–12 February 2027',17,WHITE,True);text(s,1.03,5.15,6.1,.65,'I.K. Gujral Punjab Technical University, Kapurthala, Punjab\nDepartment of Computer Science & Engineering',12,MUTED)
# thumbnail official images
image_cover(s,IMG/'image-7.png',8.35,1.85,4.2,3.95)
text(s,8.38,5.97,4,.3,'PROJECT: CHRONOAPK  •  PS #2',10,TEAL,True,'Aptos Mono',PP_ALIGN.CENTER)

# 12 roadmap / wrap
s=base('What ChronoAPK delivers — and what comes next',num=12)
rect(s,.75,1.53,5.75,4.66,'102B2A','2B5C50');label(s,1.05,1.85,3,'DELIVERED IN THIS PROTOTYPE',TEAL)
for i,t in enumerate(['Local APK / evidence upload workflow','Explainable static risk indicators','JSON / CSV / text timeline normalization','10-minute IOC correlation + graph payload','Synthetic demo case + report export']):bullet(s,1.06,2.35+i*.62,4.9,t,12,WHITE,TEAL)
rect(s,6.85,1.53,5.75,4.66,PANEL,LINE);label(s,7.15,1.85,3,'NEXT ITERATION',ORANGE)
for i,t in enumerate(['Harden parsing for obfuscated / unusual APKs','Expand accepted mobile log source adapters','Immutable acquisition manifest + audit trail','Timezone ambiguity review and analyst decisions','Optional, analyst-reviewed intel enrichment']):bullet(s,7.16,2.35+i*.62,4.9,t,12,WHITE,ORANGE)
text(s,.75,6.5,11.8,.3,'TAKEAWAY   ChronoAPK connects what an app can do with what the device observed — and makes the reasoning reviewable.',13,TEAL,True)

# 13 evidence interpretation guardrails — informed by the attached project deck's evidence-first framing
s=base('Forensic guardrails: indicators guide inquiry, not verdicts',num=13)
label(s,.75,1.42,4,'EVIDENCE-FIRST INTERPRETATION',TEAL)
for i,(a,b,c,d) in enumerate([
 ('DECLARED PERMISSION','The APK requests a capability.','Does not prove the capability was used.',ORANGE),
 ('STATIC STRING / API','A string or API marker is present in readable package content.','Does not prove execution or an active C2 session.',BLUE),
 ('TIMELINE IOC MATCH','A supplied network event target matches an embedded indicator in a time window.','Supports a correlation; does not establish causality or attribution.',RED)]):
 y=1.95+i*1.28;rect(s,.78,y,7.2,1.02,PANEL,LINE);label(s,1.03,y+.16,2.35,a,d);text(s,3.38,y+.14,2.15,.65,b,11,WHITE,True);text(s,5.72,y+.16,1.96,.65,c,10,MUTED)
rect(s,8.35,1.95,4.2,3.58,'102B2A','2B5C50');label(s,8.65,2.25,3.3,'TRANSPARENT REPORTING',TEAL)
for i,t in enumerate(['Show the rule and matched evidence','Keep evidence separate from analyst hypothesis','Use synthetic fixtures for demonstrations','Preserve original input for independent review']):bullet(s,8.67,2.78+i*.58,3.45,t,11,WHITE,TEAL)
text(s,.82,6.05,11.6,.57,'Current ChronoAPK is static triage + supplied-log correlation. It does not execute apps, acquire device data, confirm runtime behavior, or make a malware verdict.',12,ORANGE,True)

# 14 user value and implementation status, incorporating useful context from the companion project PDF
s=base('Useful for triage — with boundaries made explicit',num=14)
label(s,.75,1.42,4,'WHO BENEFITS / CURRENT SCOPE',TEAL)
for i,(h,d,col) in enumerate([
 ('FORENSIC INVESTIGATORS','Quickly review APK clues beside normalized supplied evidence records.',BLUE),
 ('SECURITY ANALYSTS','Prioritize suspicious packages using understandable, repeatable rule hits.',TEAL),
 ('RESEARCH & RESPONSE TEAMS','Share case context using a graph, attack-chain summary and portable report.',PURPLE)]):
 y=1.9+i*1.15;rect(s,.78,y,5.9,.91,PANEL,LINE);label(s,1.02,y+.16,2.25,h,col);text(s,3.15,y+.15,3.2,.55,d,11,WHITE)
rect(s,7.05,1.9,5.45,3.2,PANEL,LINE);label(s,7.35,2.2,3.9,'IMPLEMENTED IN THIS PROTOTYPE',TEAL)
for i,t in enumerate(['Androguard DEX inventory + invocation links','BD-001 / BD-002 static leads + cert parsing','UTC timeline; invalid bucket + duplicate flags','10-minute IOC correlation + graph + export']):bullet(s,7.36,2.68+i*.48,4.65,t,10,WHITE,TEAL)
rect(s,7.05,5.33,5.45,.8,'342A1E','65523A');text(s,7.28,5.46,5.0,.5,'Next: harden rare APK formats, add source adapters, support analyst review of timestamp assumptions and deepen the audit trail.',10,ORANGE,True)
text(s,.82,5.75,5.85,.64,'Evidence handling roadmap: preserve original timestamp + source reference, mark invalid/ambiguous times separately, and flag duplicates without silently deleting them.',11,MUTED)
text(s,.82,6.52,11.7,.3,'A robust investigation tool makes both its findings and its uncertainty visible.',13,TEAL,True)

prs.core_properties.title='ChronoAPK | HackDefend’26';prs.core_properties.subject='Mobile evidence timeline and APK security analysis';prs.core_properties.author='NextGen Builders'
prs.save(OUT);print(OUT)
