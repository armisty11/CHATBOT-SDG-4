"""Validated, deterministic educational tool implementations."""
from tools.retrieval import rank

def plan_study(subject, days, minutes_per_day):
    sessions = []
    for day in range(1, days+1):
        if days == 1:
            focus = "Review core ideas; practice; check errors"
        elif day == 1:
            focus = "Review key concepts and identify weak areas"
        elif day == days:
            focus = "Self-test, correct errors, and recap"
        else:
            focus = "Practice questions and revisit earlier mistakes"
        review = round(minutes_per_day * .25)
        practice = round(minutes_per_day * .5)
        sessions.append({"day":day,"focus":focus,"review_min":review,"practice_min":practice,"recap_min":minutes_per_day-review-practice})
    return {"status":"ok","subject":subject,"days":days,"minutes_per_day":minutes_per_day,"total_minutes":days*minutes_per_day,"sessions":sessions,"tip":"Take a short break between blocks when needed; adjust to your own workload."}

def calculate_score(correct, total):
    if correct > total:
        return {"status":"error","detail":"Correct answers cannot exceed the total number of items."}
    percent = round(100*correct/total, 2)
    return {"status":"ok","correct":correct,"total":total,"percentage":percent,"incorrect":total-correct,"note":"This is a raw practice score, not an official school grade."}

def generate_quiz(topic, count=3):
    if words := rank(topic):
        questions=[]
        for item in words:
            for q in item["quiz"]:
                questions.append({"source_id":item["id"],"topic":item["title"],"question":q["q"],"answer":q["a"],"basis":item["passages"][0]["document"],"original_pdf_pages":sorted({p["original_pdf_page"] for p in item["passages"]})})
                if len(questions) == count:
                    break
            if len(questions) == count:
                break
        return {"status":"ok","topic":topic,"questions":questions,"requested_count":count,"actual_count":len(questions)}
    return {"status":"no_match","detail":"No curated questions found for that topic. Try fractions, photosynthesis, grammar, or active recall."}
