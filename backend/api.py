import os
import joblib
from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from db import run
from models import ask, cost_of, GROQ_URL, SMALL, BIG

# Only these addresses may be called, so nobody can misuse the server
ALLOWED = {GROQ_URL, "https://api.openai.com/v1"}
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROUTER_PATH = os.path.join(BASE_DIR, "router.joblib")
ALLOW_SERVER_KEY = os.getenv("ALLOW_SERVER_KEY", "true").lower() == "true"

router = None
if os.path.exists(ROUTER_PATH):
    from features import embed
    router = joblib.load(ROUTER_PATH)

app = FastAPI(docs_url="/api/docs", openapi_url="/api/openapi.json")
origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",") if o.strip()]
if os.getenv("VERCEL_URL"):
    origins.append(f"https://{os.getenv('VERCEL_URL')}")
app.add_middleware(CORSMiddleware, allow_origins=origins,
                   allow_methods=["*"], allow_headers=["*"])

routes = APIRouter(prefix="/api")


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
    # An empty key uses the server's Groq key, only when allowed and only for Groq
    if not model.key and (model.url != GROQ_URL or not ALLOW_SERVER_KEY):
        raise ValueError("A key is needed for this address")
    return ask(question, model.name, model.key or None, model.url)


@routes.post("/chat")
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


@routes.get("/history")
def history():
    rows, _ = run("SELECT id, question, model, saved FROM logs ORDER BY id DESC LIMIT 8")
    total, _ = run("""SELECT COUNT(*) AS asked, COALESCE(SUM(used_small),0) AS small,
                      COALESCE(SUM(saved),0) AS saved FROM logs""")
    return {"rows": rows, "total": total[0]}


@routes.post("/feedback")
def feedback(f: Feedback):
    run("UPDATE logs SET feedback = ? WHERE id = ?", (int(f.good), f.id))
    return {"ok": True}


app.include_router(routes)
