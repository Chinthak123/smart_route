import { useState } from "react";
import Ask, { API } from "./Ask.jsx";
import History from "./History.jsx";
import Settings from "./Settings.jsx";

const url = "https://api.groq.com/openai/v1";

export default function App() {
  const [models, setModels] = useState({
    small: { url, key: "", name: "openai/gpt-oss-20b" },
    big: { url, key: "", name: "openai/gpt-oss-120b" },
  });
  const [version, setVersion] = useState(0);

  return (
    <main className="page">
      <header className="grid">
        {/* our own mark: one path splitting into two */}
        <svg width="22" height="22" viewBox="0 0 22 22" aria-label="SmartRoute"
             style={{ gridColumn: "1 / 3" }}>
          <path d="M2 11h7l8-7M9 11l8 7" fill="none" stroke="#202020" strokeWidth="3" />
        </svg>
        <nav style={{ gridColumn: "5 / 7" }}>
          <a href={`${API}/docs`}>API docs</a><br />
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

      <Settings models={models} setModels={setModels} />
      <Ask models={models} onAnswered={() => setVersion((v) => v + 1)} />
      <History version={version} />
    </main>
  );
}
