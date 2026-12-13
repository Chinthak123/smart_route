import { useEffect, useRef, useState } from "react";

export const API = (
  import.meta.env.VITE_API_URL ||
  (import.meta.env.DEV ? "http://localhost:8000" : "/api")
).replace(/\/$/, "");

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
    const text = await res.text();
    let json = {};
    try { json = text ? JSON.parse(text) : {}; } catch {}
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
          placeholder="Ask a question" onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              if (!busy) send();
            }
          }} />
        <p className="muted" style={{ fontSize: 13, marginTop: 6, marginBottom: 10 }}>
          Enter to send, Shift+Enter for new line
        </p>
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
              <p style={{ display: "flex", gap: 16 }}>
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
