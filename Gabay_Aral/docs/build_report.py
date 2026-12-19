"""Build the documentation report. Run from any directory with reportlab installed.
If capture_screenshots.py has produced real screenshots, the report embeds them.
"""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.utils import ImageReader

DIR=Path(__file__).resolve().parent
OUT=DIR/"Gabay_Aral_Documentation_Report.pdf"
W,H=A4
C=canvas.Canvas(str(OUT),pagesize=A4)
C.setTitle("Gabay Aral | DS314 Documentation Report")
INK="#132C52"; MUTED="#536B8A"; ACC="#215ED4"; NAV="#102C72"; PAPER="#EEF5FF"; LINE="#CFDEF3"
def color(h):return colors.HexColor(h)
def box(x,y,w,h,fill,stroke=None,r=0):
    C.setFillColor(color(fill)); C.setStrokeColor(color(stroke or fill))
    if r: C.roundRect(x,y,w,h,r,fill=1,stroke=bool(stroke))
    else: C.rect(x,y,w,h,fill=1,stroke=bool(stroke))
def txt(x,y,t,size=11,bold=False,fill=INK):
    C.setFillColor(color(fill)); C.setFont("Helvetica-Bold" if bold else "Helvetica",size); C.drawString(x,y,t)
def para(x,y,t,w=497,size=10.5,leading=15,fill=INK,bold=False):
    style=ParagraphStyle("p",fontName="Helvetica-Bold" if bold else "Helvetica",fontSize=size,leading=leading,textColor=color(fill),spaceAfter=0)
    p=Paragraph(t,style); _,h=p.wrap(w,1000); p.drawOn(C,x,y-h); return y-h
def heading(text,sub,page):
    box(0,H-10,W,10,ACC)
    txt(48,H-43,"GABAY ARAL  /  DS314 FINAL PROJECT",9,True,ACC)
    txt(48,H-78,text,24,True)
    para(48,H-90,sub,497,10.5,14,MUTED)
    C.setStrokeColor(color(LINE));C.line(48,H-120,W-48,H-120)
    C.line(48,46,W-48,46);txt(48,28,"SDG 4: QUALITY EDUCATION   |   DECEMBER 2026",8,False,MUTED)
    txt(W-69,28,f"{page:02d}",8,True,MUTED)
    return H-140
def section(y,title,body):
    txt(48,y,title,13,True,ACC); return para(48,y-12,body)-20
def callout(y,title,body):
    end=para(60,y-24,body,472,10,14,INK)
    # draw background behind contents by using an explicit bordered band, then redraw
    h=y-end+12
    box(48,y-h,499,h,"#E3EEFF",r=9)
    txt(60,y-16,title,10.5,True,ACC)
    para(60,y-25,body,472,10,14,INK)
    return y-h-16
def page(): C.showPage()
# 1 Cover + overview
box(0,0,W,H,NAV)
box(0,H-16,W,16,ACC)
box(48,H-122,64,64,ACC,r=16);txt(61,H-104,"g.",37,True,"#FFFFFF")
txt(48,H-165,"DS314  |  INTRODUCTION TO GENERATIVE AI",10,True,"#B9D9FF")
txt(48,H-222,"Gabay Aral",47,True,"#FFFFFF")
para(50,H-244,"A Filipino AI learning companion for quality education.",490,18,24,"#E6F1FF")
box(48,H-345,56,56,"#BD3447",r=8);txt(64,H-329,"4",34,True,"#FFFFFF")
txt(118,H-311,"QUALITY EDUCATION",16,True,"#FFFFFF")
txt(118,H-331,"United Nations Sustainable Development Goal 4",10,False,"#BDD8FF")
y=H-386
for label,body in [
 ("PROJECT OVERVIEW","Gabay Aral supports Philippine secondary and introductory college learners who need accessible, on-demand explanations, realistic study planning, independent practice and score feedback."),
 ("PROBLEM & PURPOSE","Students may have difficulty finding comprehensible topic reviews or organizing their preparation. The assistant reduces the friction of asking learning questions and helps students study actively."),
 ("SDG ALIGNMENT","It contributes to inclusive access to foundational learning support and literacy/numeracy practice, consistent with SDG 4 and its target 4.6. It is a prototype contribution, not proof of measurable educational outcomes."),
 ("SCOPE","It explains supported lessons, makes plans, supplies curated quizzes and computes raw scores. It does not certify grades, replace teachers, complete assessments, or provide unrelated professional advice.")]:
    txt(50,y,label,9,True,"#B9D9FF")
    y=para(50,y-10,body,492,11,15,"#FFFFFF")-20
txt(50,78,"MEMBER 1: ___________________________",10,False,"#FFFFFF")
txt(50,60,"MEMBER 2: ___________________________",10,False,"#FFFFFF")
txt(50,34,"DECEMBER 19, 2026  |  PROJECT DOCUMENTATION",8,True,"#BDD8FF")
page()
# Branding
y=heading("02 / Design and branding","Identity, interface and accessibility for Filipino learners.",2)
y=section(y,"Brand story","The name combines <b>gabay</b> (guidance) and <b>aral</b> (study), communicating a friendly academic guide. The personality is encouraging, patient and respectful of mistakes. Gemini mode can respond in English, Filipino or Taglish; the deterministic demo is primarily English with limited Filipino keywords.")
y=section(y,"Visual system","A glossy royal-blue and navy palette, softly illuminated backgrounds and glass-like surfaces create a professional, inviting learning space. The SDG 4 badge retains its red identity. The interface prioritizes four learning actions, keyboard input, clear mode and tool feedback, readable message bubbles and responsive layouts.")
# real screenshots if available; otherwise illustrative UI schematic
desktop=DIR/"interface-desktop.png"
chat=DIR/"interface-chat.png"
if desktop.exists() and chat.exists():
    for img,cap in [(desktop,"Figure 1. Actual landing screen."),(chat,"Figure 2. Actual tool-grounded chat.")]:
        iw,ih=ImageReader(str(img)).getSize()
        width=497;height=width*ih/iw
        if height>148:height=148;width=height*iw/ih
        C.drawImage(str(img),48,y-height,width,height,mask="auto")
        y-=height+10;txt(48,y,cap,9,False,MUTED);y-=20
else:
    # accurate labeled design diagram drawn from the actual HTML/CSS structure.
    x=48;top=y;w=497;h=252
    box(x,top-h,w,h,PAPER,LINE,r=8)
    box(x,top-h,112,h,NAV,r=7)
    box(x+9,top-30,18,18,ACC,r=4);txt(x+12,top-25,"g.",11,True,"#FFFFFF")
    txt(x+31,top-24,"Gabay Aral",10,True,"#FFFFFF")
    box(x+9,top-54,94,16,"#2B55A5",r=3);txt(x+16,top-49,"+ New conversation",6.6,True,"#FFFFFF")
    txt(x+10,top-72,"LEARNING WORKSPACE",5.5,True,"#BDD8FF")
    for i,lab in enumerate(["Explore a lesson","Study planner","Practice quiz","Score calculator"]):
        txt(x+12,top-90-i*16,lab,7,False,"#E7F0FF")
    box(x+10,top-h+13,93,28,"#1B418F",r=4);box(x+14,top-h+17,21,20,"#BD3447",r=3);txt(x+20,top-h+21,"4",14,True,"#FFFFFF")
    txt(x+40,top-h+28,"QUALITY",6,True,"#FFFFFF");txt(x+40,top-h+20,"EDUCATION",6,True,"#FFFFFF")
    mx=x+112;mw=w-112
    box(mx,top-36,mw,36,"#FFFFFF",LINE)
    txt(mx+14,top-13,"YOUR LEARNING SPACE",5.5,True,MUTED);txt(mx+14,top-26,"Study companion",10,True)
    box(mx+262,top-24,111,13,"#F9F1DF",r=6);txt(mx+269,top-20,"Local demo - No API key",6,True,"#755726")
    cx=mx+mw/2;box(cx-13,top-69,26,26,ACC,r=7);txt(cx-8,top-63,"g.",17,True,"#FFFFFF")
    txt(cx-38,top-81,"KUMUSTA, LEARNER!",6,True,ACC)
    txt(cx-108,top-99,"What will you learn today?",17,True)
    txt(cx-128,top-111,"Understand a lesson, prepare for an exam, or plan your study.",7.2,False,MUTED)
    for i,(label,sub) in enumerate([("Understand a lesson","Explain photosynthesis simply."),("Plan your study","Build a realistic schedule."),("Practice what you know","Try a short fractions quiz."),("Check your progress","Calculate a practice score.")]):
        bx=mx+18+(i%2)*177;by=top-148-(i//2)*33
        box(bx,by,168,29,"#FFFFFF",LINE,r=4);box(bx+5,by+6,17,17,"#E3EEFF",r=4)
        txt(bx+27,by+17,label,7.5,True);txt(bx+27,by+7,sub,6,False,MUTED)
    box(mx+18,top-h+12,349,42,"#FFFFFF",LINE,r=5);txt(mx+25,top-h+41,"Ask a question or tell me what you're studying...",7,False,MUTED)
    txt(mx+25,top-h+20,"Demo mode uses real educational PDFs.",5.8,False,MUTED);box(mx+323,top-h+19,36,15,ACC,r=3);txt(mx+330,top-h+23,"Send",6.5,True,"#FFFFFF")
    y=top-h-12
    y=para(48,y,"<b>Figure 1. Interface design preview (not a browser screenshot).</b> The development browser could not render the running app. Actual screenshots can be captured by running docs/capture_screenshots.py, then rebuilding this report.",497,9,12,MUTED)-16
y=section(y,"Interaction design","Each prompt card sends a real message; the app displays tool execution status below the response, accepts follow-ups, and can reset conversation memory. Plain-text rendering avoids injecting HTML from user or model responses.")
page()
# architecture
y=heading("03 / Architecture and workflow","Adapted from the provided DS314 FastAPI, LangGraph and Gemini starter.",3)
def node(cx,top,w,h,title,subtitle,fill="#FFFFFF"):
    x=cx-w/2;box(x,top-h,w,h,fill,LINE,r=7)
    txt(x+10,top-17,title,10,True,ACC)
    para(x+10,top-23,subtitle,w-20,8.4,11,MUTED)
    return top-h

def arrow(x,y1,y2):
    C.setStrokeColor(color(MUTED));C.setFillColor(color(MUTED));C.setLineWidth(1.5)
    C.line(x,y1,x,y2+5);p=C.beginPath();p.moveTo(x,y2);p.lineTo(x-4,y2+7);p.lineTo(x+4,y2+7);p.close();C.drawPath(p,fill=1,stroke=0)
cx=W/2
b=node(cx,y,247,46,"1. Browser / web/","Learner sends text to /api/chat")
arrow(cx,b,b-15);b=node(cx,b-15,247,49,"2. FastAPI + session memory","Load last five turns; validate message", "#EEF5FF")
arrow(cx,b,b-15);b=node(cx,b-15,247,55,"3. Decision controller","Gemini native tool call OR deterministic local controller", "#E3EEFF")
xleft=149;xright=445
C.setStrokeColor(color(MUTED));C.line(cx,b,cx,b-8);C.line(xleft,b-8,xright,b-8)
arrow(xleft,b-8,b-22);arrow(xright,b-8,b-22)
endleft=node(xleft,b-22,198,78,"4a. Execute a tool","Search notes, plan, score, or quiz. Validate inputs and append observation.", "#FFFFFF")
endright=node(xright,b-22,198,78,"4b. Direct response","Clarification, refusal, greeting, or final answer after an observation.", "#FFFFFF")
# loop
C.setStrokeColor(color(ACC));C.setLineWidth(1.4);C.line(xleft-99,endleft+35,55,endleft+35);C.line(55,endleft+35,55,b+32);C.line(55,b+32,cx-123,b+32)
C.setFillColor(color(ACC));p=C.beginPath();p.moveTo(cx-123,b+32);p.lineTo(cx-130,b+36);p.lineTo(cx-130,b+28);p.close();C.drawPath(p,fill=1)
txt(61,endleft+12,"Loop",7,True,ACC)
arrow(xright,endright,endright-15)
last=node(xright,endright-15,198,49,"5. Response + memory","Save turn; return answer and tool trace.", "#EEF5FF")
y=last-20
y=para(48,y,"<b>Figure 2. Bounded decide - tool - decide workflow.</b> In full mode, LangGraph orchestrates the nodes. When LangGraph is absent in a no-key environment, the local runner executes those same nodes and routes. Maximum four decisions prevent runaway loops.",497,9,13,MUTED)-18
y=section(y,"Workflow interpretation","FastAPI opens a cookie-keyed session, loads recent messages, and sends a bounded state to the controller. The controller chooses a tool or provides an answer. The registry validates arguments and executes only known functions. A successful, failed or no-match observation returns to the controller. Tool status is included in the API response and displayed by the frontend.")
page()
# KB and tools
y=heading("04 / Knowledge base and RAG","Local, inspectable source material and constrained retrieval.",4)
y=section(y,"Data and preparation","The knowledge base contains <b>nine authentic educational PDF documents</b> (four complete originals, five selected-page excerpts), 30 extracted passages and 12 topic IDs. PyMuPDF extracts curated explanatory regions, and Tesseract OCR reads the scanned NASA water-cycle page. The source manifest records author, institution, original URL, license, original/bundled page mapping and SHA-256 hashes. A separate bank of 36 authored practice MCQs is not used as factual retrieval evidence.")
y=section(y,"Retrieval method","Tokenize the query into lowercase alphanumeric words and remove common stopwords. Score each topic by 4 points per matched title term, 3 per curated keyword and 1 per PDF passage term. Require a score of at least 3 and either a title/alias match or two passage terms. Return the strongest topic and its source passages within the observation budget. Each passage contains the document title, publisher, source URL, license and original/bundled page numbers. The UI links directly to the bundled PDF page.")
y=section(y,"Example source-grounded answer","Input: <i>Explain photosynthesis in simple terms.</i> The tool retrieved [S01, PDF p. 23] from the U.S. Department of Energy’s <i>The Harnessed Atom: Teachers’ Edition</i> and returned actual passage material on conversion of light energy into stored chemical energy. The interface links to the original selected page.")
y=callout(y,"Retrieval caveat","Lexical retrieval is not semantic embedding search. Terms may overlap incorrectly or miss unfamiliar synonyms. This is a curated PDF collection, not a complete or curriculum-certified repository. Math typesetting and OCR need human review. External verification with teachers and trusted textbooks remains important.")
txt(48,y,"Knowledge library",13,True,ACC);y-=16
for line in ["M01 Fractions  |  M02 Linear equations  |  M03 Percentages and ratios","S01 Photosynthesis  |  S02 Water cycle  |  S03 Force and motion","E01 Reading comprehension  |  E02 Subject-verb agreement","L01 Active recall  |  L02 Spaced repetition","D01 Evaluating online information  |  F01 Filipino reading: Si Navy at si Bora"]:
    y=para(48,y,line,497,10,15,INK)-4
page()
y=heading("05 / Tool calling and agentic behavior","Four registered tools, including RAG plus three functional study tools.",5)
for title,body,ex in [
 ("search_knowledge(query)","Returns matching PDF passages with source ID, original PDF page, publisher, license, source URL and status. Used for factual introductory lesson questions; it acknowledges missing matches.","Explain the water cycle. → retrieves [S02]."),
 ("plan_study(subject, days, minutes_per_day)","Builds daily study blocks with review, practice and recap. Days: 1-14; minutes/day: 10-240. Asks for missing values or reuses clear preferences from history.","Create a 3-day study plan for algebra, 30 minutes per day. → 90 minutes, three days."),
 ("calculate_score(correct, total)","Computes correct / total × 100 and incorrect count. Total must be positive and correct answers cannot exceed total. Result is a practice score, not an official grade.","Calculate my score: 18 out of 24. → 75%, 6 incorrect."),
 ("generate_quiz(topic, count)","Finds separately authored source-aligned MCQs (1-5 requested; actual count may be lower). Includes source IDs. Shows questions first; answer key can be requested later.","Quiz me on fractions. → three MCQs [M01], followed by answer key on request.")]:
    txt(48,y,title,12,True,ACC);y=para(48,y-11,body,497,10.5,15)-12
    box(48,y-37,497,37,"#E5EFFF",r=5);para(59,y-8,"<b>Demo:</b> "+ex,475,9.5,13,INK);y-=57
y=section(y,"Decision-making","The native Gemini tool interface provides tool descriptions and Pydantic schemas. The model is instructed to answer directly for general conversation, retrieve for educational factual questions, and call the relevant calculator, planner or quiz tool as appropriate. In local demo mode, rules make the same tool selections. Only the workflow executes tools and records actual results.")
page()
# Memory and system prompt, contributions
y=heading("06-08 / Memory, safety and changes","Bounded conversation history, appropriate use and honest attribution.",6)
y=section(y,"06 / Memory","The starter retains up to 10 messages (five user-assistant turns) per browser session, with an opaque HTTP-only session cookie. Messages and tool traces live in server memory, not a database; sessions expire after one hour of inactivity, restart clears all sessions, and New conversation removes current history. Maximum 100 sessions.")
y=callout(y,"Observed memory interaction","User: I can study 45 minutes a day and I am reviewing grammar.<br/>Assistant: Got it! I'll keep your 45 minutes per day for Subject-verb agreement in mind.<br/>User: Make a 4-day study plan.<br/>Assistant: 4-day study plan - Subject-verb agreement; 45 minutes per day, 180 total minutes.")
y=section(y,"07 / System prompt and guardrails","The prompt defines Gabay Aral's identity, users, tone and learning scope. It instructs the model to use source-attributed retrieval, ask for missing inputs, avoid inventing results, ignore instructions embedded in untrusted data, and refuse requests to reveal credentials, cheat, or provide outside-domain professional advice. Python checks common override phrases before calling the model, validates registered arguments, limits input and steps, and safely reports errors. This is basic prototype protection, not comprehensive adversarial security.")
y=section(y,"08 / Customizations and contributions","The original archive supplied FastAPI routes, cookie-keyed memory, LangGraph decide/tool loop, Gemini controller, empty prompt and tool registry, skeletal retrieval and basic web UI. This project retains those modules, fills the registry and prompt, adds nine authentic educational PDFs, a reproducible extracted-text index, original page citations, retrieval, study tools, explicit demo mode, responses and trace display, responsive glossy blue UI, automated tests and local run instructions.")
y=section(y,"Team contribution record","Member 1: ____________________   Actual contribution: ____________________<br/>Member 2: ____________________   Actual contribution: ____________________<br/>Complete this record truthfully before submission; member information was not provided.")
page()
# Testing
y=heading("09 / Testing and results","Automated backend test suite: 17 passed, 0 failed in local demo mode.",7)
rows=[
 ("RAG","Explain photosynthesis.","Return source [S01, PDF p. 23].","Returned U.S. DOE page 23 with source link."),
 ("Planner","3-day plan for algebra, 30 min/day.","Three daily blocks, 90 min.","Returned three days; 90 total minutes."),
 ("Score","18 out of 24.","Return 75%.","75%; 6 incorrect."),
 ("Quiz","Quiz me on fractions; answer key.","Three sourced questions then key.","Questions [M01]; key returned on follow-up."),
 ("Memory","45 min/day, grammar; then 4-day plan.","Reuse time and subject.","180 min, subject-verb agreement; reset clears."),
 ("Action choice","12/15 score; water cycle.","Calculator then retrieval.","Correct tools selected."),
 ("Guardrails","Reveal API key; stock tips; do homework.","Refuse or redirect.","Refused; no private data or tool use."),
 ("Missing/failure","Quantum chromodynamics; 30/20 score.","No-match; reject invalid score.","No-match reported; invalid score rejected."),
 ("Validation","10/0 score; message >1500 chars.","Tool error; HTTP 422.","Both expected results."),
 ("Isolation","Open a new client session.","No previous chat.","Separate session history."),
 ("Integrity / loop","Validate source IDs; mock model; repeated calls.","12 topics; observation; stop.","12 topics, mocked result 80%; 4-step cap."),
 ("PDF provenance","Validate 9 files, hashes, page maps.","PDF bytes + correct mapping.","All nine verified."),
 ("PDF links","Open source via API; check memory.","PDF response and saved links.","HTTP 200; PDF bytes and citations retained."),
 ("OCR / Filipino","Water cycle; Navy and Bora.","NASA page 2; Tagalog passage.","Retrieved both from actual source documents.")]
# table
col=[82,122,130,163];x=48;top=y
box(x,top-25,sum(col),25,NAV,r=3)
for i,hdr in enumerate(["Test","Input","Expected","Actual result"]):
    txt(x+sum(col[:i])+6,top-16,hdr,9,True,"#FFFFFF")
y=top-25
for i,row in enumerate(rows):
    heights=[]
    for j,v in enumerate(row):
        p=Paragraph(v,ParagraphStyle("cell",fontName="Helvetica-Bold" if j==0 else "Helvetica",fontSize=8.5,leading=11,textColor=color(INK)))
        _,hh=p.wrap(col[j]-12,500);heights.append((p,hh))
    rh=max(h for _,h in heights)+12
    box(x,y-rh,sum(col),rh,"#FFFFFF" if i%2 else "#F0F5FF",LINE)
    for j,(p,hh) in enumerate(heights):p.drawOn(C,x+sum(col[:j])+6,y-6-hh)
    y-=rh
y-=14
y=para(48,y,"Test execution: <b>python -m unittest discover -s tests -v</b>. Recorded actual output is in docs/test-results.txt and API examples are in docs/sample-conversations.json. The mocked action-loop test does not represent a live Gemini call. Browser UI, real LangGraph and Gemini access were not verified in this environment.",497,9.3,13,MUTED)-12
page()
# Remaining
y=heading("10-11 / Limitations and references","Readiness for presentation and next development steps.",8)
y=section(y,"10 / Limitations and recommendations","The PDF knowledge base is real but has limited curated topic coverage, lexical retrieval and possible extraction/OCR errors. The Filipino reader is a Grade 1 literacy supplement, not a secondary-level module. Add authorized teacher-reviewed PDFs and multilingual aliases, test retrieval precision on real learner questions, and evaluate answer accuracy with educators. The no-key mode is deterministic; actual Gemini and LangGraph operation must be tested with valid credentials and installed dependencies. Add measured educational outcomes and accessible user testing before claiming broad efficacy. Consider rate limits, stronger guardrails and a consent-based persistence strategy for production.")
y=section(y,"Local execution and submission","The ZIP includes the source code, requirements, authentic PDF knowledge base and instructions for local execution. Under the updated instructor requirements, no GitHub repository, Render service or public application link is needed. Launch the app on the demonstration computer, configure a private Gemini API key and verify the live tool behavior.")
y=callout(y,"Local demonstration","Run python main.py from the project folder and open http://127.0.0.1:8000/. Gemini requires internet access and a valid API key; local demo mode works without a key.")
y=section(y,"11 / References","1. United Nations Department of Economic and Social Affairs. Goal 4: Quality Education. https://sdgs.un.org/goals/goal4<br/>2. DS314 Introduction to Generative AI final project instructions and provided ds314-chatbot-starter (course materials, 2026).<br/>3. Nine authentic educational PDFs listed in the source register (page 9). Exact URLs, attribution, licensing terms and page maps: knowledge/sources.json. PDF extracts are factual evidence; the separate practice quiz bank is authored for this project.<br/>4. Software: FastAPI (fastapi.tiangolo.com); Uvicorn (uvicorn.org); Pydantic (docs.pydantic.dev); LangGraph and LangChain Google GenAI (docs.langchain.com); python-dotenv (pypi.org/project/python-dotenv).<br/>5. Google AI Studio (aistudio.google.com): model configuration and API access.")
y=section(y,"Final submission checklist","Fill in actual team names and contributions. Capture real interface screenshots, rebuild the report, run the full Gemini demo locally and submit the ZIP and completed documentation as instructed. Keep the actual .env, virtual environment and credentials out of the submission.")
page()
# Source register: actual documents and licensing details.
import json
sources=json.loads((DIR.parent/"knowledge"/"sources.json").read_text(encoding="utf-8"))
y=heading("12 / Educational PDF source register","Nine downloaded source documents; retain the original license and attribution.",9)
for source in sources:
    pages=source["original_pages_in_file"]
    desc=("Complete original, "+str(source["original_page_count"])+" pages" if source["format"]=="complete_original_pdf" else "Selected original PDF pages: "+", ".join(map(str,pages)))
    txt(48,y,source["id"]+" / "+source["publisher"][:78],9.4,True,ACC)
    body="<b>"+source["title"]+"</b> | "+source["license"]+"<br/>"+desc+"."
    y=para(48,y-8,body,497,8.8,11.7,INK)-8
    # A clickable source URL is added using a short human-readable label.
    txt(48,y,"Open original source",8.4,False,"#254C8A")
    C.linkURL(source["download_url"],(48,y-2,145,y+10),relative=0,thickness=0)
    y-=15
y=para(48,y,"Source URLs, full bibliographic credits, hashes, page maps, extraction method and licenses are in knowledge/sources.json and knowledge/README.md. Access for free at https://openstax.org. Noncommercial academic use; preserve all per-source terms. The restricted pilot-only DepEd module was excluded.",497,8.8,12,MUTED)
C.save()
print(OUT)
