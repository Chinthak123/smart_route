import os
import pandas as pd
from models import ask, cost_of, SMALL, BIG, PRICE

# Stop early if prices are missing, because savings would be meaningless
if any(sum(p) == 0 for p in PRICE.values()):
    raise SystemExit("Fill in PRICE in models.py first.")


def is_correct(question, truth, reply):
    """The big model acts as the examiner."""
    verdict, _, _ = ask(
        f"Question: {question}\nCorrect answer: {truth}\nStudent answer: {reply}\n"
        "Is the student answer correct? Reply with only YES or NO.", BIG)
    return int(verdict.strip().upper().startswith("YES"))


# Reload finished work so we never pay for the same question twice
rows = pd.read_csv("results.csv").to_dict("records") if os.path.exists("results.csv") else []
done = {r["question"] for r in rows}

for q in pd.read_csv("questions.csv").itertuples():
    if q.question in done:
        continue
    row = {"question": q.question}
    for name, model in [("small", SMALL), ("big", BIG)]:
        reply, tokens_in, tokens_out = ask(q.question, model)
        row[f"{name}_reply"] = reply
        row[f"{name}_cost"] = cost_of(model, tokens_in, tokens_out)
        row[f"{name}_ok"] = is_correct(q.question, q.answer, reply)
    rows.append(row)
    pd.DataFrame(rows).to_csv("results.csv", index=False)
    print(len(rows), "done")
