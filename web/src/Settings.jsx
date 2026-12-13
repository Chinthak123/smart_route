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
