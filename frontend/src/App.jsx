import { useState } from "react";

async function post(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || "Something went wrong. Check the backend terminal.");
  return data;
}

export default function App() {
  const [question, setQuestion] = useState("");
  const [query, setQuery] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function run(task) {
    setLoading(true);
    setError("");
    try {
      await task();
    } catch (e) {
      setError(e.message);
    }
    setLoading(false);
  }

  const generate = () => run(async () => {
    setQuery(null);
    setResult(null);
    setQuery(await post("/api/sql/generate", { question }));
  });

  const execute = () => run(async () => {
    setResult(await post("/api/sql/execute", { sql: query.sql }));
  });

  return (
    <div style={{ maxWidth: 800, margin: "auto", fontFamily: "sans-serif" }}>
      <h1>Natural Language to SQL Dashboard</h1>

      <input
        style={{ width: "70%", padding: 8 }}
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        placeholder="Ask about your sales data"
      />
      <button onClick={generate} disabled={loading || !question}>Generate SQL</button>

      {loading && <p>Please wait...</p>}
      {error && <p style={{ color: "red" }}>{error}</p>}

      {query && (
        <>
          <pre style={{ whiteSpace: "pre-wrap" }}>{query.sql}</pre>
          <p>{query.explanation}</p>
          <button onClick={execute} disabled={loading}>Run Query</button>
        </>
      )}

      {result && (
        <table border="1" cellPadding="8">
          <thead>
            <tr>{result.columns.map((c) => <th key={c}>{c}</th>)}</tr>
          </thead>
          <tbody>
            {result.rows.map((row, i) => (
              <tr key={i}>{row.map((value, j) => <td key={j}>{value}</td>)}</tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}