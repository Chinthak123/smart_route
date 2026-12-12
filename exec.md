# SmartRoute Execution State (`exec.md`)

**Last updated:** 2026-12-13 02:21 (+05:30)  
**Workspace:** `D:\smartroute` (OS: Windows, PowerShell, Python 3.13.2)  
**Source plan:** `D:\smartroute\plan.md`

---

## How to work with the user (Rules from `plan.md`)

- Act as a **teacher**, not just a coder. The user is an AI & Data Science student who wants to understand every line.
- Follow the 5-part loop **strictly one step at a time**:
  1. **Logic first** (simple words + small example, no code yet, ask `"Ready for the code?"`)
  2. **Code** (show code from `plan.md`, create the file, keep comments)
  3. **Explain** (block by block in simple words)
  4. **Check** (give command & expected output, wait for user to paste result)
  5. **Quiz** (ask one short question; continue only when user says `"next"`)
- Never build several steps at once.
- If something fails, explain the cause before changing code.
- Never put API keys in code, logs, or Git.
- **Note for Windows PowerShell:** Avoid `\"` inside `"..."` in `python -c "..."` one-liners (use single quotes inside double quotes instead).
- **Special user request:** When the entire project is finished, create **`build.md`** summarizing the complete build/chat history.

---

## Where We Stopped

- **Completed:** Steps **0, 1, 2, 3, 4, 5**.
- **Current Step:** **Step 6: The API** — **Phase 1 (Logic first) was already explained**, and we ended asking **"Ready for the code?"**.
- **Next action tomorrow:** Confirm the user is ready (or if they say `"ready"` / `"yes"`), proceed directly to **Step 6 — Phase 2 (Code)**: create `D:\smartroute\backend\api.py`, explain it block by block, and guide the user through checking `uvicorn api:app --reload` at `http://localhost:8000/docs`.

---

## Completed Steps Log

### Step 0: Setup — DONE
- Created `D:\smartroute\backend\venv` (Python 3.13.2) and installed: `fastapi` (`0.168.0`), `uvicorn` (`0.56.0`), `openai` (`3.68.0`), `python-dotenv` (`1.2.4`), `pandas` (`3.1.2`), `scikit-learn` (`1.10.0`), `sentence-transformers` (`6.3.0`), `joblib` (`1.6.0`).
- Created `backend/.env` (user pasted their `GROQ_API_KEY` from `console.groq.com`) and `backend/.gitignore`.
- **Check:** User ran `pip list` and verified all packages.
- **Quiz:** Passed (`.env` + `.gitignore` protect the API key).

### Step 1: Talk to a model — DONE
- Created `backend/models.py` (`GROQ_URL`, `SMALL = "openai/gpt-oss-20b"`, `BIG = "openai/gpt-oss-120b"`, `ask()`, `cost_of()`).
- **Check:** User ran `ask('Say hi', SMALL)` -> `('Hello! 👋 How can I help you today?', 73, 31)`.
- Updated `PRICE` in `backend/models.py` from Groq's documented rates (USD per 1M tokens):
  - `SMALL`: `(0.17, 0.36)`
  - `BIG`: `(0.33, 0.71)`
- **Quiz:** Explained (`cost_of` returns `None` instead of `0.0` for unknown models to distinguish *"unknown price"* from *"$0.00 / free"*).

### Step 2: Make the question set — DONE
- Created `backend/questions.csv` and expanded it from 8 starter rows to **100 unique rows** (`(100, 2)`, 0 nulls), all verifiable answers checked in Python:
  - ~30 easy general/math/science questions
  - 20 Manglish questions (easy facts + word/math problems)
  - ~50 harder traps (letter/digit counting, multi-digit arithmetic & number theory, modified logic riddles, Python/binary/hex tracing)

### Step 3: Collect both models' answers — DONE
- Created `backend/collect.py` (calls both `SMALL` and `BIG`, computes cost, uses `BIG` via `is_correct()` as examiner, checkpoints `results.csv` after every question).
- **Check:** User ran `python collect.py` and generated `backend/results.csv`:
  - `rows: 100`
  - `small_ok`: `1` = `92`, `0` = `8`
  - `big_ok`: `1` = `94`, `0` = `6`
- **Quiz:** Explained (per-row saving acts as a checkpoint so restarts don't pay twice; spot-checking verdicts catches AI examiner grading mistakes).

### Step 4: Train the router — DONE
- Created `backend/features.py` (`SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")`) and `backend/train.py` (`LogisticRegression(class_weight="balanced", max_iter=1000)`, 70/30 stratified split with `random_state=42`).
- **Check:** User ran `python train.py`, creating `backend/router.joblib`:
  - `level 0.3: quality 90% (random 94%, all-big 97%), saved 40%`
  - `level 0.5: quality 97% (random 94%, all-big 97%), saved 38%`
  - `level 0.7: quality 97% (random 94%, all-big 97%), saved 34%`
  - `level 0.9: quality 97% (random 95%, all-big 97%), saved 28%`
- **Quiz:** Explained (held-out `test` split verifies generalization; comparing against `random` proves ML beats coin-flipping on an imbalanced dataset).

### Step 5: The database — DONE
- Created `backend/db.py` (`DB = "logs.db"`, `run()` helper, `logs` table with `id`, `question`, `model`, `used_small`, `saved`, `feedback`, `time`).
- **Check:** User verified schema in PowerShell via `python -c "import db; print(db.run('PRAGMA table_info(logs)'))"` (all 7 columns confirmed in `backend/logs.db`).
- **Quiz:** Explained (`?` placeholders block SQL injection and safely handle quotes/apostrophes).

---

## Current Files in `D:\smartroute`

- `D:\smartroute\plan.md`
- `D:\smartroute\exec.md`
- `D:\smartroute\backend\.env` (contains user's `GROQ_API_KEY`; ignored by Git)
- `D:\smartroute\backend\.gitignore`
- `D:\smartroute\backend\venv\`
- `D:\smartroute\backend\models.py`
- `D:\smartroute\backend\questions.csv` (100 rows)
- `D:\smartroute\backend\collect.py`
- `D:\smartroute\backend\results.csv` (100 graded rows)
- `D:\smartroute\backend\features.py`
- `D:\smartroute\backend\train.py`
- `D:\smartroute\backend\router.joblib`
- `D:\smartroute\backend\db.py`
- `D:\smartroute\backend\logs.db`

---

## Remaining Steps

- **Step 6: The API** (`backend/api.py`) — *Resume here at Phase 2 (Code)*
- **Step 7: The page layout** (`web/` Vite + React, `index.css`, `App.jsx`; follow Design rules in `plan.md`)
- **Step 8: Ask a question** (`web/src/Ask.jsx` + wire into `App.jsx`)
- **Step 9: Bring your own models** (`web/src/Settings.jsx` + wire into `App.jsx`)
- **Step 10: Show the savings** (`web/src/History.jsx` + wire into `App.jsx`)
- **Finish:** Interview practice questions from `plan.md` + save full **`build.md`**
