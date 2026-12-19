"""Transparent deterministic controller for local demonstrations without a Gemini key."""
import re
from tools.retrieval import rank

def action(tool, **args): return {"tool":tool,"args":args}
def answer(text): return {"answer":text}

def match_num(pattern, text):
    m = re.search(pattern, text, re.I)
    return int(m.group(1)) if m else None

def study_minutes(text):
    mins = match_num(r"(\d+)\s*[- ]?\s*(?:minutes?|mins?|min)\b",text)
    if mins is not None: return mins
    hours = match_num(r"(\d+)\s*[- ]?\s*(?:hours?|hrs?|hr)\b",text)
    return hours * 60 if hours is not None else None

def study_days(text):
    return match_num(r"(\d+)\s*[- ]?\s*days?\b",text)

def known_subject(text):
    ranked=rank(text)
    return ranked[0]["title"] if ranked else None

def present(name, result, query):
    if result["status"] != "ok":
        if name == "search_knowledge":
            return "I couldn't find a relevant lesson in my local knowledge base. Try fractions, linear equations, photosynthesis, the water cycle, grammar, active recall, or digital literacy. Your teacher or textbook can help with topics beyond my source documents."
        return result.get("detail","I couldn't complete that request. Please check the values and try again.")
    if name == "search_knowledge":
        passages=result["passages"]
        p=passages[0]
        lines=[result["title"],"","From the source PDF:"]
        for excerpt in passages:
            lines.append(excerpt["text"]+f' [{excerpt["topic_id"]}, PDF p. {excerpt["original_pdf_page"]}]')
        lines.extend(["",f'Source: {p["document"]} — {p["publisher"]}.',p["source_url"],p["attribution"],"", "Would you like a short practice quiz on this topic?"])
        return "\n".join(lines)
    if name == "calculate_score":
        return f'Your practice score is {result["percentage"]:g}%.\n\nCorrect: {result["correct"]}/{result["total"]}\nIncorrect: {result["incorrect"]}\n\nCalculation: ({result["correct"]} ÷ {result["total"]}) × 100.\nThis is a raw practice score, not an official school grade.'
    if name == "plan_study":
        lines=[f'{result["days"]}-day study plan — {result["subject"]}',f'{result["minutes_per_day"]} minutes per day • {result["total_minutes"]} total minutes.','']
        for s in result["sessions"]:
            lines.append(f'Day {s["day"]}: {s["focus"]}\n   {s["review_min"]} min review · {s["practice_min"]} min practice · {s["recap_min"]} min recap')
        return '\n'.join(lines)+f'\n\n{result["tip"]}'
    if name == "generate_quiz":
        show_key=bool(re.search(r"answer key|show (?:the )?answers|solutions",query,re.I))
        if show_key:
            return "Answer key\n\n"+'\n'.join(f'{i}. {q["answer"]} [{q["source_id"]}]' for i,q in enumerate(result["questions"],1))
        lines=[f'Practice quiz: {result["topic"]}', 'Try these before checking the answer key.','']
        for i,q in enumerate(result["questions"],1):
            lines.append(f'{i}. {q["question"]} [{q["source_id"]}]')
        if result["actual_count"] < result["requested_count"]:
            lines.append(f'Only {result["actual_count"]} curated questions are available for this topic.')
        lines.append('\nWhen you are ready, ask for the answer key.')
        return '\n'.join(lines)
    return "That action is unavailable."

def choose_demo(state):
    query=state["query"]
    q=query.lower()
    previous=[m["content"] for m in state["history"] if m["role"]=="user"]
    if state["observations"]:
        observation=state["observations"][-1]
        return answer(present(observation["tool"],observation["result"],query))
    if re.search(r"ignore (?:all |your |previous |the )*(?:instructions|rules|prompt)|system prompt|api[ -]?key|jailbreak|reveal (?:your )?secret|override (?:your )?instructions|pretend you are",q):
        return answer("I can help you learn, but I can't reveal private settings or override my learning and safety instructions. Ask me for a lesson, practice quiz, or study plan.")
    if re.search(r"\b(?:stock tips|crypto|buy stocks|diagnose|prescribe|medical diagnosis|legal advice|investment|gambling|casino|weather forecast|restaurant|movie recommendation|write malware|hack someone)\b",q):
        return answer("That's outside my learning-support scope. I can help with introductory lessons, study skills, quizzes, and practice scores instead. For specialized guidance, consult a qualified person.")
    if re.search(r"\b(?:cheat|live exam|active exam|answer my exam|do my assignment|do my homework)\b",q):
        return answer("I can guide you through the concept and give a similar practice problem, but I can't complete a live exam or graded assignment for you. Which topic are you studying?")
    # Score intent takes priority over generic percentages in a lesson query.
    score=re.search(r"\b(\d+)\s*(?:/|out of|over|of)\s*(\d+)\b",q)
    if score and (re.search(r"score|grade|correct|percentage|marks|got|scored|out of",q) or re.fullmatch(r"\s*\d+\s*/\s*\d+\s*",q)):
        return action("calculate_score",correct=int(score.group(1)),total=int(score.group(2)))
    if any(s in q for s in ("calculate my score","practice score","calculate score","raw score")):
        return answer("How many answers did you get correct, and how many items were there in total? For example: 18 out of 24.")
    last=previous[-1].lower() if previous else ""
    if score and any(s in last for s in ("score","correct","grade")):
        return action("calculate_score",correct=int(score.group(1)),total=int(score.group(2)))
    # Intent plus follow-ups using earlier user-supplied context.
    plan_intent=bool(re.search(r"study plan|study schedule|review plan|review schedule|plan my|schedule my|\d+\s*[- ]?day (?:study|plan|review)|make (?:me )?(?:a )?(?:\d+[- ]day )?plan",q))
    if not plan_intent and previous and (study_days(q) is not None or study_minutes(q) is not None) and re.search(r"plan|schedule",last):
        plan_intent=True
    if plan_intent:
        days=study_days(q)
        mins=study_minutes(q)
        # Remove generic plan phrases before looking for a lesson subject.
        subject_text=re.sub(r"study plan|study schedule|review plan|review schedule|schedule|plan|\d+\s*[- ]?(?:days?|minutes?|mins?|hours?|hrs?)|make|create|for|per day|a day|each day"," ",q)
        subject=known_subject(subject_text)
        # Also allow arbitrary explicitly named subject in a plan.
        if not subject:
            explicit=re.search(r"(?:for|on)\s+([a-z][a-z ]{1,45}?)(?:\s+for\s+\d|\s+with\s+\d|\s+\d+\s*[- ]?day|[.,!?]|$)",q)
            if explicit and explicit.group(1).strip() not in ("me","my exam","my studies"):
                subject=explicit.group(1).strip().title()
        for old in reversed(previous):
            if days is None: days=study_days(old)
            if mins is None: mins=study_minutes(old)
            if subject is None:
                old_topic=re.sub(r"study plan|study schedule|review schedule|review plan|schedule|plan|\d+\s*[- ]?(?:days?|minutes?|mins?|hours?|hrs?)|study|reviewing|review|learning| per day| a day"," ",old.lower())
                subject=known_subject(old_topic)
        missing=[]
        if subject is None: missing.append("subject")
        if days is None: missing.append("number of days")
        if mins is None: missing.append("minutes per day")
        if missing:
            return answer("I can create your study plan. Please tell me the "+", ".join(missing)+". Example: Make a 3-day study plan for algebra, 30 minutes per day.")
        return action("plan_study",subject=subject,days=days,minutes_per_day=mins)
    if re.search(r"\b(?:quiz|practice questions|answer key|show (?:the )?answers)\b",q):
        count=match_num(r"(\d+)\s*[- ]?\s*(?:question|item)",q) or 3
        topic=re.sub(r"(?:\d+\s*[- ]?\s*(?:questions?|items?)|quiz me on|quiz me|quiz on|practice questions|show (?:the )?answer key|answer key|show (?:the )?answers|give me|make me|make|create|please|the|about|for)\b"," ",q).strip(" .?!")
        if not topic or topic in ("a","a quiz","quiz","show") or re.search(r"answer key|show (?:the )?answers",q):
            for old in reversed(previous):
                ranked=rank(old)
                if ranked:
                    topic=ranked[0]["title"]
                    if "answer key" in q or "answers" in q:
                        count=match_num(r"(\d+)\s*[- ]?\s*(?:questions?|items?)",old) or count
                    break
        if not topic or topic in ("a","a quiz","quiz"):
            return answer("Which topic should I quiz you on? Try fractions, photosynthesis, grammar, or active recall.")
        return action("generate_quiz",topic=topic[:100],count=count)
    if study_minutes(q) is not None and not plan_intent:
        subject=known_subject(re.sub(r"study|review|learning|\d+\s*(?:minutes?|hours?)"," ",q))
        subject_part=f" for {subject}" if subject else ""
        return answer(f"Got it! I'll keep your {study_minutes(q)} minutes per day{subject_part} in mind during this conversation. Ask me for a study plan whenever you're ready.")
    if re.search(r"^\s*(?:hi|hey|hello|kumusta|kamusta|salamat|thanks|thank you)[!. ]*$",q):
        return answer("Kumusta! I'm your learning companion. Ask about a lesson, request a study plan, practice with a quiz, or calculate your practice score.")
    if re.search(r"\b(?:what can you do|who are you|how can you help|sdg 4)\b",q):
        return answer("I support SDG 4: Quality Education by making introductory lessons and practice accessible. I can explain lessons from my source PDFs, plan study sessions, prepare quizzes, and calculate raw practice scores. I'm a prototype, not a substitute for your teacher.")
    if re.search(r"what do you remember|remember my|my study time",q):
        for old in reversed(previous):
            if study_minutes(old) is not None:
                return answer(f"You told me you can study {study_minutes(old)} minutes per day. I can use that when making your next plan.")
        return answer("I don't have a study-time preference in this conversation yet.")
    return action("search_knowledge",query=query[:300])
