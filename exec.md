# SmartRoute Execution State (`exec.md`)

**Last updated:** 2026-12-13 19:10 (+05:30)  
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

- **Completed:** Steps **0, 1, 2, 3, 4, 5, 6, 7, 8, 9**.
- **Current Step:** **Step 10: Show the savings** — Phase 1 (Logic first).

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

### Step 6: The API — DONE
- Created `backend/api.py` (`ALLOWED`, `router.joblib` loading with length fallback, CORS for `http://localhost:5173`, Pydantic models `Model`/`Chat`/`Feedback`, `POST /chat`, `GET /history`, `POST /feedback`).
- **Check:** User started `uvicorn api:app --reload` in `backend\venv` and tested `POST /chat` with `"what is 2+2"` via Swagger UI (`http://localhost:8000/docs`) -> `200 OK`, `id: 1`, `model: "openai/gpt-oss-120b"`, `confidence: 0.49103453755378723`, `rule: "trained router"`.
- **Quiz:** Explained (`call()` blocks empty keys for non-Groq URLs so the server's `GROQ_API_KEY` is never sent to a different API provider).

### Step 7: The page layout — DONE
- Scaffolded Vite + React app in `D:\smartroute\web` and ran `npm install`.
- Replaced `web/src/index.css` (8-column grid, Instrument Sans, flat monochrome design rules) and `web/src/App.jsx`, and deleted unused `web/src/App.css`.
- **Check:** User ran `npm run dev` and verified the layout at `http://localhost:5173`.
- **Quiz:** Explained (`@media (max-width: 760px)` sets `grid-column: 1 / -1` so labels and content stack full-width on narrow mobile screens instead of squishing side by side).

### Step 8: Ask a question — DONE
- Created `web/src/Ask.jsx` (`question`, `level`, `result`, `status`, `busy`, `Ctrl+K` shortcut, `POST /chat`, `POST /feedback`, two model tiles) and wired `<Ask />` into `web/src/App.jsx`.
- User-requested polish in `Ask.jsx`: added `Enter`-to-send (`Shift+Enter` for newline) on `<textarea>` and `gap: 16` flex spacing between `Good answer` and `Bad answer`.
- **Check:** User tested asking questions in browser (`http://localhost:5173`) and confirmed it worked.
- **Quiz:** Explained (`?.` optional chaining avoids crashing when `result` is `null` before a question is answered or while a request is in flight).

### Step 9: Bring your own models — DONE
- Created `web/src/Settings.jsx` (URL, masked API key, and model name inputs for both `small` and `big` models) and lifted `models` state up into `web/src/App.jsx`.
- User-requested layout polish: placed `<Settings>` above `<Ask>` in `App.jsx` for easy access at the top, and explained Strictness (`level`) threshold vs. router confidence `p`.
- **Quiz:** Explained (lifting `models` up to parent `App` lets sibling `Settings` edit it and sibling `Ask` read it).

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
- `D:\smartroute\backend\api.py`
- `D:\smartroute\web\` (Vite + React app: `index.css`, `App.jsx`, `Ask.jsx`, `Settings.jsx`)

---

## Remaining Steps

- **Step 10: Show the savings** (`web/src/History.jsx` + wire into `App.jsx`) — *In progress*
- **Finish:** Interview practice questions from `plan.md` + save full **`build.md`**
