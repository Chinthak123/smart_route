# SmartRoute: build it and learn it

## Instructions for the agent

You are my teacher, not just my coder. I am an AI and Data Science student and I want to understand every line.

Follow this loop for **every step**, one step per reply:

1. **Logic first.** Explain in simple words what we are building and why. Use a small example. Do not write any code yet. Ask: "Ready for the code?"
2. **Code.** After I say yes, show the code from this file and create the file. Keep the comments.
3. **Explain.** Go through the code block by block in simple words.
4. **Check.** Tell me the command to run and what I should see. Wait for me to paste the result.
5. **Quiz.** Ask me one short question about the step. Continue only when I say "next".

Rules:
- Never build several steps at once.
- If something fails, explain the cause before changing code.
- If a package or model in this file is out of date, tell me and explain the change before making it.
- Never put API keys in code, logs or Git.

## What we are building

SmartRoute sends easy questions to a small, cheap AI model and hard ones to a big model.

- **Input:** a question
- **Output:** the answer, the model used and the estimated money saved
- **Flow:** React screen → FastAPI → router → small or big model → SQLite log

```
smartroute/
  backend/  models.py  features.py  collect.py  train.py  db.py  api.py
            questions.csv  .env  .gitignore
  web/      (React app made with Vite)
```

## Design rules

The look is a quiet documentation site, like the reference screenshot (base-ui.com). Attach the screenshot to the chat too. Copy its style, not its logo or text.

- White page, near-black text, one font (Instrument Sans).
- An 8-column grid. Small labels sit in the left column and content starts at column 3.
- A large, regular-weight headline with tight line spacing, aligned left.
- Underlined text links instead of filled buttons.
- Flat grey square tiles with captions underneath. Thin lines between table rows.
- Lots of empty space.
- **Not allowed:** gradients, purple, glass effects, shadows, rounded cards, chat bubbles, sparkle icons, emoji, centered hero sections, UI kits.

---

## Step 0: Setup

**Logic:** A virtual environment keeps this project's packages separate. The `.env` file keeps your key out of the code.

```bash
mkdir smartroute && cd smartroute
mkdir backend && cd backend
python -m venv venv
# Windows: venv\Scripts\activate     Mac/Linux: source venv/bin/activate
pip install fastapi uvicorn openai python-dotenv pandas scikit-learn sentence-transformers joblib
```

`backend/.env` (get the key from console.groq.com):
```
GROQ_API_KEY=paste_your_key_here
```

`backend/.gitignore`:
```
.env
venv/
__pycache__/
*.db
*.joblib
results.csv
```

**Check:** `pip list` shows fastapi and openai.

## Step 1: Talk to a model

**Logic:** Everything depends on one function: send a question to a model and get back the reply and the number of tokens used. Tokens are the pieces of text you pay for, so tokens × price = cost.

`backend/models.py`
```python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()                                   # read .env

GROQ_URL = "https://api.groq.com/openai/v1"     # Groq accepts OpenAI-style calls
SMALL = "openai/gpt-oss-20b"                    # cheap model
BIG = "openai/gpt-oss-120b"                     # expensive model

# US dollars per 1 million tokens: (input, output).
# Fill these in from Groq's pricing page before Step 3.
PRICE = {SMALL: (0.0, 0.0), BIG: (0.0, 0.0)}


def ask(prompt, model, key=None, url=GROQ_URL):
    """Send one question. Return (reply, input_tokens, output_tokens)."""
    client = OpenAI(base_url=url, api_key=key or os.getenv("GROQ_API_KEY"),
                    max_retries=5)              # waits and retries on rate limits
    r = client.chat.completions.create(
        model=model, messages=[{"role": "user", "content": prompt}])
    return (r.choices[0].message.content or "",
            r.usage.prompt_tokens, r.usage.completion_tokens)


def cost_of(model, tokens_in, tokens_out):
    """Cost in dollars, or None if we don't know this model's price."""
    if model not in PRICE:
        return None
    price_in, price_out = PRICE[model]
    return (tokens_in * price_in + tokens_out * price_out) / 1_000_000
```

**Check:** `python -c "from models import *; print(ask('Say hi', SMALL))"` prints a reply and two numbers.

## Step 2: Make the question set

**Logic:** The router learns from examples. We need questions with **known correct answers**, some easy and some hard. If the small model gets them all right, there is nothing to learn.

`backend/questions.csv` (a starter; grow it to at least 100 rows, ideally 1,000)
```csv
question,answer
What is the capital of Kerala?,Thiruvananthapuram
What is 15 percent of 200?,30
Kerala de thalasthanam eth aanu?,Thiruvananthapuram
How many days are in a leap year?,366
A bat and ball cost 110 rupees. The bat costs 100 more than the ball. What does the ball cost?,5 rupees
How many times does the letter r appear in the word strawberry?,3
What is the sum of all prime numbers below 30?,129
If 3 machines make 3 parts in 3 minutes how long do 100 machines take to make 100 parts?,3 minutes
```

Help me collect harder questions from public datasets that include answers, and add my own Manglish ones.

**Check:** the file opens with two columns. Put quotes around any question that contains a comma.

## Step 3: Collect both models' answers

**Logic:** Ask both models every question, then have the big model mark each reply right or wrong. This creates our training data. Progress is saved after each question, so a restart continues where it stopped.

`backend/collect.py`
```python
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
```

**Check:** `python collect.py` creates `results.csv`. Read about 50 verdicts yourself, because the examiner can be wrong.

## Step 4: Train the router

**Logic:** A computer cannot read words directly, so an **embedding** turns each question into a list of numbers. Similar questions get similar numbers. Logistic regression then learns: "can the small model handle this one?" We test on questions it never saw.

`backend/features.py`
```python
from sentence_transformers import SentenceTransformer

# One shared encoder, so training and the live app see questions the same way
encoder = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")


def embed(questions):
    return encoder.encode(list(questions))
```

`backend/train.py`
```python
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from features import embed

df = pd.read_csv("results.csv")

# The router needs examples of both success and failure
if df.small_ok.value_counts().reindex([0, 1], fill_value=0).min() < 5:
    raise SystemExit("Need at least 5 right and 5 wrong small-model answers. Add questions.")

X = embed(df.question)
train, test = train_test_split(np.arange(len(df)), test_size=0.3,
                               stratify=df.small_ok, random_state=42)

router = LogisticRegression(class_weight="balanced", max_iter=1000)
router.fit(X[train], df.small_ok.iloc[train])

t = df.iloc[test]
p = router.predict_proba(X[test])[:, 1]          # chance the small model is enough

for level in [0.3, 0.5, 0.7, 0.9]:
    use_small = p >= level
    share = use_small.mean()
    quality = np.where(use_small, t.small_ok, t.big_ok).mean()
    cost = np.where(use_small, t.small_cost, t.big_cost).sum()
    # what random picking would score with the same share of small-model calls
    random_quality = share * t.small_ok.mean() + (1 - share) * t.big_ok.mean()
    print(f"level {level}: quality {quality:.0%} (random {random_quality:.0%}, "
          f"all-big {t.big_ok.mean():.0%}), saved {1 - cost / t.big_cost.sum():.0%}")

joblib.dump(router, "router.joblib")
```

**Check:** `python train.py` prints four lines. The router is useful only if it beats "random". With few questions, the numbers will swing a lot.

## Step 5: The database

**Logic:** We record each question, the model used, the money saved and the user's feedback. SQLite is a database in a single file. We never store API keys.

`backend/db.py`
```python
import sqlite3

DB = "logs.db"


def run(sql, args=()):
    """Run one SQL command. Return (rows, id_of_new_row)."""
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    with con:                                   # saves changes automatically
        cur = con.execute(sql, args)            # ? placeholders block SQL injection
        rows = [dict(r) for r in cur.fetchall()]
    con.close()
    return rows, cur.lastrowid


run("""CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY, question TEXT, model TEXT,
    used_small INTEGER, saved REAL, feedback INTEGER,
    time TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
```

**Check:** `python -c "import db"` creates `logs.db`.

## Step 6: The API

**Logic:** The API is the middle person. It takes a question, asks the router, calls the chosen model and logs the result. If that model fails, it tries the other one. Until a router is trained, a simple rule (short question = small model) keeps the app working.

`backend/api.py`
```python
import os
import joblib
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from db import run
from models import ask, cost_of, GROQ_URL, SMALL, BIG

# Only these addresses may be called, so nobody can misuse the server
ALLOWED = {GROQ_URL, "https://api.openai.com/v1"}

router = None
if os.path.exists("router.joblib"):
    from features import embed
    router = joblib.load("router.joblib")

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])


class Model(BaseModel):
    url: str = GROQ_URL
    key: str = ""
    name: str


class Chat(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    level: float = Field(0.7, ge=0, le=1)
    small: Model = Model(name=SMALL)
    big: Model = Model(name=BIG)


class Feedback(BaseModel):
    id: int
    good: bool


def chance_small_is_enough(question):
    if router is None:                          # fallback rule
        return 1.0 if len(question) < 200 else 0.0
    return float(router.predict_proba(embed([question]))[0, 1])


def call(model, question):
    # An empty key uses the server's Groq key, and only for Groq
    if not model.key and model.url != GROQ_URL:
        raise ValueError("A key is needed for this address")
    return ask(question, model.name, model.key or None, model.url)


@app.post("/chat")
def chat(c: Chat):
    if c.small.url not in ALLOWED or c.big.url not in ALLOWED:
        raise HTTPException(400, "That API address is not allowed.")

    p = chance_small_is_enough(c.question)
    used_small = p >= c.level
    first, backup = (c.small, c.big) if used_small else (c.big, c.small)

    try:
        chosen = first
        answer, tokens_in, tokens_out = call(first, c.question)
    except Exception:
        try:
            chosen, used_small = backup, not used_small
            answer, tokens_in, tokens_out = call(backup, c.question)
        except Exception:
            raise HTTPException(502, "Neither model replied. Check the key and model names.")

    # Saved = estimated big-model cost minus actual cost, for the same tokens
    saved = 0.0
    actual = cost_of(chosen.name, tokens_in, tokens_out)
    if_big = cost_of(c.big.name, tokens_in, tokens_out)
    if used_small and actual is not None and if_big is not None:
        saved = if_big - actual

    _, log_id = run("INSERT INTO logs (question, model, used_small, saved) VALUES (?,?,?,?)",
                    (c.question, chosen.name, int(used_small), saved))
    return {"id": log_id, "answer": answer, "model": chosen.name,
            "used_small": used_small, "confidence": p, "saved": saved,
            "rule": "trained router" if router else "length rule"}


@app.get("/history")
def history():
    rows, _ = run("SELECT id, question, model, saved FROM logs ORDER BY id DESC LIMIT 8")
    total, _ = run("""SELECT COUNT(*) AS asked, COALESCE(SUM(used_small),0) AS small,
                      COALESCE(SUM(saved),0) AS saved FROM logs""")
    return {"rows": rows, "total": total[0]}


@app.post("/feedback")
def feedback(f: Feedback):
    run("UPDATE logs SET feedback = ? WHERE id = ?", (int(f.good), f.id))
    return {"ok": True}
```

**Check:** `uvicorn api:app --reload`, then open http://localhost:8000/docs and try `/chat` with `{"question": "What is 2+2?"}`.

## Step 7: The page layout

**Logic:** Build the look before the features. One 8-column grid lines everything up. React splits the screen into reusable pieces called components.

```bash
# in the smartroute folder, second terminal
npm create vite@latest web -- --template react
cd web && npm install
```

Replace `web/src/index.css`:
```css
@import url("https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500&display=swap");

:root {
  color-scheme: light;
  --paper: #ffffff; --ink: #202020; --muted: #6b6b6b;
  --tile: #f2f2f2; --rule: #d4d4d4;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: var(--paper); color: var(--ink);
       font: 400 15px/1.5 "Instrument Sans", sans-serif; }

.page { max-width: 1100px; margin: 0 auto; padding: 32px 40px 120px; }
.grid { display: grid; grid-template-columns: repeat(8, 1fr); column-gap: 20px; row-gap: 16px; }
section { margin-top: 88px; }

.label { grid-column: 1 / 3; font-weight: 400; font-size: 15px; }
.body  { grid-column: 3 / 7; }
.wide  { grid-column: 3 / 9; }

h1 { grid-column: 1 / 6; margin-top: 56px; font-weight: 400;
     font-size: clamp(32px, 4.4vw, 50px); line-height: 1.04; letter-spacing: -0.025em; }
p + p { margin-top: 14px; }

a, .link { color: inherit; background: none; border: 0; font: inherit; cursor: pointer;
           text-decoration: underline; text-underline-offset: 4px; }
.link:disabled { color: var(--muted); cursor: wait; }
:focus-visible { outline: 2px solid var(--ink); outline-offset: 3px; }

input, textarea { width: 100%; border: 0; border-bottom: 1px solid var(--rule);
                  background: none; font: inherit; color: inherit; padding: 8px 0; }
input[type="range"] { accent-color: var(--ink); border: 0; }
textarea { resize: vertical; min-height: 72px; font-size: 20px; }
fieldset { border: 0; grid-column: span 3; }

/* the two model tiles: the chosen one turns black */
.tiles { display: flex; gap: 20px; margin: 28px 0; }
.tile { width: 140px; }
.square { aspect-ratio: 1; background: var(--tile); display: grid; place-items: center; }
.dot { border-radius: 50%; background: var(--ink); }
.tile.chosen .square { background: var(--ink); }
.tile.chosen .dot { background: var(--paper); }
.tile span { display: block; margin-top: 8px; font-size: 13px; }

table { width: 100%; border-collapse: collapse; table-layout: fixed; }
td { border-top: 1px solid var(--rule); padding: 10px 12px 10px 0;
     overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
.answer { white-space: pre-wrap; overflow-wrap: anywhere; }
.muted { color: var(--muted); }

@media (max-width: 760px) {
  .page { padding: 24px 20px 80px; }
  .grid > *, h1, .label, .body, .wide, fieldset { grid-column: 1 / -1; }
}
```

Replace `web/src/App.jsx` and delete `App.css`:
```jsx
export default function App() {
  return (
    <main className="page">
      <header className="grid">
        {/* our own mark: one path splitting into two */}
        <svg width="22" height="22" viewBox="0 0 22 22" aria-label="SmartRoute"
             style={{ gridColumn: "1 / 3" }}>
          <path d="M2 11h7l8-7M9 11l8 7" fill="none" stroke="#202020" strokeWidth="3" />
        </svg>
        <nav style={{ gridColumn: "5 / 7" }}>
          <a href="http://localhost:8000/docs">API docs</a><br />
          <a href="https://github.com">GitHub</a>
        </nav>
        <h1>Easy questions shouldn’t pay big model prices</h1>
      </header>

      <section className="grid">
        <div className="body">
          <p>SmartRoute reads each question and sends it to a small or a big model.</p>
          <p>You get the answer, see which model wrote it and how much was saved.</p>
        </div>
      </section>
    </main>
  );
}
```

**Check:** `npm run dev`, open http://localhost:5173. You see the headline, lined up like the screenshot.

## Step 8: Ask a question

**Logic:** **State** is what a component remembers, such as the typed text. When state changes, React redraws the screen. We send the question to the API and fill in the tile for the model that answered.

`web/src/Ask.jsx`
```jsx
import { useEffect, useRef, useState } from "react";

export const API = "http://localhost:8000";

export default function Ask({ models, onAnswered }) {
  const [question, setQuestion] = useState("");
  const [level, setLevel] = useState(0.7);
  const [result, setResult] = useState(null);
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);
  const box = useRef(null);

  // Ctrl+K or Cmd+K jumps to the question box
  useEffect(() => {
    const onKey = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === "k") {
        e.preventDefault();
        box.current.focus();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  async function post(path, data) {
    const res = await fetch(API + path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    const json = await res.json();
    if (!res.ok) throw new Error(typeof json.detail === "string" ? json.detail : "Check your inputs.");
    return json;
  }

  async function send() {
    if (!question.trim()) return;
    setBusy(true); setResult(null); setStatus("Choosing a model…");
    try {
      setResult(await post("/chat", { question, level, ...models }));
      setStatus("");
      onAnswered();
    } catch (err) {
      setStatus(err.message);
    }
    setBusy(false);
  }

  async function rate(good) {
    try {
      await post("/feedback", { id: result.id, good });
      setStatus("Feedback saved.");
    } catch {
      setStatus("Feedback was not saved.");
    }
  }

  const tile = (title, size, chosen) => (
    <div className={chosen ? "tile chosen" : "tile"}>
      <div className="square"><div className="dot" style={{ width: size, height: size }} /></div>
      <span>{title}{chosen ? ", answered" : ""}</span>
    </div>
  );

  return (
    <section className="grid">
      <h2 className="label">Try it <span className="muted">(Ctrl K)</span></h2>
      <div className="body">
        <textarea ref={box} value={question} aria-label="Your question"
          placeholder="Ask a question" onChange={(e) => setQuestion(e.target.value)} />
        <label>Strictness {level}
          <input type="range" min="0" max="1" step="0.05" value={level}
            onChange={(e) => setLevel(Number(e.target.value))} />
        </label>
        <button className="link" onClick={send} disabled={busy}>Send question</button>

        <div className="tiles">
          {tile("Small model", 18, result?.used_small === true)}
          {tile("Big model", 44, result?.used_small === false)}
        </div>

        <div aria-live="polite">
          {status && <p>{status}</p>}
          {result && (
            <>
              <p className="answer">{result.answer}</p>
              <p className="muted">{result.model}, picked by the {result.rule}</p>
              <p>
                <button className="link" onClick={() => rate(true)}>Good answer</button>
                <button className="link" onClick={() => rate(false)}>Bad answer</button>
              </p>
            </>
          )}
        </div>
      </div>
    </section>
  );
}
```

In `App.jsx`, add at the top `import Ask from "./Ask.jsx";` and, just before `</main>`:
```jsx
<Ask models={{}} onAnswered={() => {}} />
```

**Check:** with both terminals running, ask a question. One tile turns black and the answer appears.

## Step 9: Bring your own models

**Logic:** A company has its own models and keys. We keep these settings in `App` (the parent) so `Ask` can use them. This is called **lifting state up**. Keys stay in memory and vanish on refresh.

`web/src/Settings.jsx`
```jsx
const LABELS = { url: "API address", key: "API key (empty = server’s Groq key)", name: "Model name" };

export default function Settings({ models, setModels }) {
  const change = (size, field, value) =>
    setModels({ ...models, [size]: { ...models[size], [field]: value } });

  return (
    <section className="grid">
      <h2 className="label">Your models</h2>
      <div className="wide" style={{ display: "flex", gap: 20, flexWrap: "wrap" }}>
        {["small", "big"].map((size) => (
          <fieldset key={size} style={{ flex: "1 1 240px" }}>
            <legend>{size === "small" ? "Small model" : "Big model"}</legend>
            {["url", "key", "name"].map((field) => (
              <input key={field} aria-label={LABELS[field]} placeholder={LABELS[field]}
                type={field === "key" ? "password" : "text"} value={models[size][field]}
                onChange={(e) => change(size, field, e.target.value)} />
            ))}
          </fieldset>
        ))}
      </div>
    </section>
  );
}
```

In `App.jsx`:
```jsx
// top of the file
import { useState } from "react";
import Settings from "./Settings.jsx";

const url = "https://api.groq.com/openai/v1";

// first lines inside App()
const [models, setModels] = useState({
  small: { url, key: "", name: "openai/gpt-oss-20b" },
  big: { url, key: "", name: "openai/gpt-oss-120b" },
});

// replace the <Ask ... /> line
<Ask models={models} onAnswered={() => {}} />
<Settings models={models} setModels={setModels} />
```

**Check:** type a wrong model name in both boxes and send. You get a clear error message.

Note: a router trained on one pair of models must be retrained for a different pair.

## Step 10: Show the savings

**Logic:** A company cares about money. We read the log and show totals and recent questions in a thin-lined table. A `version` number tells the table when to reload.

`web/src/History.jsx`
```jsx
import { useEffect, useState } from "react";
import { API } from "./Ask.jsx";

export default function History({ version }) {
  const [data, setData] = useState(null);

  useEffect(() => {
    fetch(API + "/history").then((r) => r.json()).then(setData).catch(() => setData(null));
  }, [version]);                       // reload whenever version changes

  return (
    <section className="grid">
      <h2 className="label">What it saved</h2>
      <div className="wide">
        {!data?.rows.length ? <p>Ask a question to start the log.</p> : (
          <>
            <p>{data.total.small} of {data.total.asked} questions went to the small model,
               saving an estimated ${data.total.saved.toFixed(6)}.</p>
            <table>
              <tbody>
                {data.rows.map((row) => (
                  <tr key={row.id}>
                    <td>{row.question}</td>
                    <td>{row.model}</td>
                    <td>${row.saved.toFixed(6)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
      </div>
    </section>
  );
}
```

In `App.jsx`:
```jsx
// top of the file
import History from "./History.jsx";

// inside App()
const [version, setVersion] = useState(0);

// replace the <Ask ... /> line, and add History under Settings
<Ask models={models} onAnswered={() => setVersion((v) => v + 1)} />
<History version={version} />
```

**Check:** each new question appears at the top of the table.

---

## Before putting it online
- Do not leave the empty-key option open to the public, or strangers will use your Groq quota. Add a login and rate limits.
- Use HTTPS, change the `localhost` addresses and tell users that questions are logged.
- SQLite files can be wiped by some hosts. Use PostgreSQL there.

## Finish: interview practice
Ask me these and correct my answers: Why embeddings? Why logistic regression first? How do you know the router beats random? What happens if a model is down? What are the weak points (small dataset, the AI examiner can be wrong, savings are estimates)?