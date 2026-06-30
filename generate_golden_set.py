import json, random
import pandas as pd

random.seed(7)
manifest = json.load(open("/home/claude/project/data/manifest.json"))

q_templates_act = [
 "What does {title} provide for taxpayers?",
 "Who is subject to {title}?",
 "What is the key requirement under {title}?",
]
q_templates_court = [
 "What was the outcome of the case involving {title}?",
 "What issue was disputed in {title}?",
 "What court decided the matter on {title}?",
]
q_templates_pov = [
 "What planning advice applies to {title}?",
 "What should practitioners consider regarding {title}?",
]

rows = []
for m in manifest:
    cat = m["category"]
    title = m["title"]
    docpath = f"data/docs/{m['filename']}"
    text = open(f"/home/claude/project/{docpath}").read()
    # take first 2 sentences after the header as a pseudo "answer"
    body = text.split("-"*70)[-1].strip().replace("\n", " ")
    sentences = [s.strip() for s in body.split(". ") if s.strip()]
    answer = ". ".join(sentences[:2]).strip()
    if not answer.endswith("."):
        answer += "."
    if cat == "ACT":
        q = random.choice(q_templates_act).format(title=title)
    elif cat == "COURT_JUDGEMENT":
        q = random.choice(q_templates_court).format(title=title)
    else:
        q = random.choice(q_templates_pov).format(title=title)
    rows.append({
        "ID": m["doc_id"],
        "Question": q,
        "Expected Answer": answer,
        "Source Document": m["filename"],
        "Category": cat,
    })

df = pd.DataFrame(rows)
df.to_excel("/home/claude/project/data/golden_set.xlsx", index=False)
print(len(df), "golden Q&A rows written")
print(df.head(3).to_string())
