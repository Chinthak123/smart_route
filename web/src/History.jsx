import { useEffect, useState } from "react";
import { API } from "./Ask.jsx";

export default function History({ version }) {
  const [data, setData] = useState(null);

  useEffect(() => {
    fetch(API + "/history")
      .then((r) => (r.ok ? r.json() : Promise.reject()))
      .then(setData)
      .catch(() => setData(null));
  }, [version]);                       // reload whenever version changes

  return (
    <section className="grid">
      <h2 className="label">What it saved</h2>
      <div className="wide">
        {!data?.rows?.length ? <p>Ask a question to start the log.</p> : (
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
