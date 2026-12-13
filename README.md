# SmartRoute

SmartRoute sends easy questions to a small, cheap AI model and hard ones to a big model, then shows how much money you saved.

## How it works

1. You ask a question.
2. A router checks if the small model can handle it.
3. SmartRoute sends it to the small or big model (with automatic backup if one fails) and logs the savings.

## Run locally

**1. Backend** (needs a free key from `console.groq.com` inside `backend/.env` as `GROQ_API_KEY=...`)

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate   Mac/Linux: source venv/bin/activate
pip install -r requirements.txt -r requirements-ml.txt
uvicorn api:app --reload
```

**2. Frontend** (second terminal)

```bash
cd web
npm install
npm run dev
```

Open `http://localhost:5173`.

## Deploy on Vercel

1. Push this repo to GitHub and import it at `vercel.com` (leave Root Directory as `./`).
2. Add `GROQ_API_KEY` (personal demo) or set `ALLOW_SERVER_KEY=false` (visitors enter their own key).
3. Click **Deploy**.
