import { useState } from "react";

const DEFAULTS = {
  project_name: "task tracker",
  description:
    "Build a simple task tracker with login, dashboard, and CRUD for tasks.",
  target_stack: "react + fastapi",
  constraints: "simple starter project\nclean folder structure\neasy to run locally",
};

const API_URL = "http://127.0.0.1:8000/pipeline/run";

const SECTIONS = [
  { key: "requirements", label: "Requirements" },
  { key: "architecture", label: "Architecture" },
  { key: "codegen", label: "Code Generation" },
  { key: "testing", label: "Testing" },
  { key: "review", label: "Review" },
];

export default function App() {
  const [form, setForm] = useState(DEFAULTS);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  const update = (field) => (e) =>
    setForm((f) => ({ ...f, [field]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    const payload = {
      project_name: form.project_name,
      description: form.description,
      target_stack: form.target_stack,
      constraints: form.constraints
        .split("\n")
        .map((l) => l.trim())
        .filter(Boolean),
    };

    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        const body = await res.json().catch(() => null);
        throw new Error(body?.detail || `HTTP ${res.status}`);
      }

      setResult(await res.json());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.page}>
      <h1 style={styles.title}>Agentic SDLC App</h1>
      <p style={styles.subtitle}>
        Turn an idea into requirements, architecture, code, tests, and review
        output — powered by LLM agents.
      </p>

      <form onSubmit={handleSubmit} style={styles.form}>
        <label style={styles.label}>
          Project Name
          <input
            style={styles.input}
            value={form.project_name}
            onChange={update("project_name")}
            required
          />
        </label>

        <label style={styles.label}>
          Description
          <textarea
            style={styles.textarea}
            rows={3}
            value={form.description}
            onChange={update("description")}
            required
          />
        </label>

        <label style={styles.label}>
          Target Stack
          <input
            style={styles.input}
            value={form.target_stack}
            onChange={update("target_stack")}
            required
          />
        </label>

        <label style={styles.label}>
          Constraints (one per line)
          <textarea
            style={styles.textarea}
            rows={3}
            value={form.constraints}
            onChange={update("constraints")}
          />
        </label>

        <button type="submit" disabled={loading} style={styles.button}>
          {loading ? "Running SDLC Pipeline…" : "Run SDLC Pipeline"}
        </button>
      </form>

      {loading && <p style={styles.loading}>Running SDLC pipeline… this may take a minute.</p>}

      {error && <p style={styles.error}>Error: {error}</p>}

      {result && (
        <div style={styles.results}>
          <h2 style={styles.resultsTitle}>Pipeline Result</h2>

          <div style={styles.meta}>
            <span><strong>Current stage:</strong> {result.current_stage}</span>
            <span style={{ marginLeft: 24 }}>
              <strong>Iterations:</strong> {result.iteration_count}
            </span>
            {result.review && (
              <span style={{ marginLeft: 24 }}>
                <strong>Approved:</strong>{" "}
                <span style={{ color: result.review.approved ? "#22c55e" : "#ef4444" }}>
                  {result.review.approved ? "Yes" : "No"}
                </span>
                {" — Score: "}
                {result.review.score}/10
              </span>
            )}
          </div>

          {SECTIONS.map(({ key, label }) =>
            result[key] ? (
              <details key={key} style={styles.section}>
                <summary style={styles.sectionHeader}>{label}</summary>
                <pre style={styles.pre}>
                  {JSON.stringify(result[key], null, 2)}
                </pre>
              </details>
            ) : null
          )}
        </div>
      )}
    </div>
  );
}

const styles = {
  page: {
    maxWidth: 820,
    margin: "0 auto",
    padding: "32px 16px",
    fontFamily: "system-ui, -apple-system, sans-serif",
    color: "#e4e4e7",
    background: "#18181b",
    minHeight: "100vh",
  },
  title: {
    fontSize: 28,
    margin: 0,
  },
  subtitle: {
    color: "#a1a1aa",
    marginBottom: 24,
  },
  form: {
    display: "flex",
    flexDirection: "column",
    gap: 14,
  },
  label: {
    display: "flex",
    flexDirection: "column",
    fontSize: 14,
    fontWeight: 600,
    gap: 4,
  },
  input: {
    padding: "8px 10px",
    borderRadius: 6,
    border: "1px solid #3f3f46",
    background: "#27272a",
    color: "#e4e4e7",
    fontSize: 14,
  },
  textarea: {
    padding: "8px 10px",
    borderRadius: 6,
    border: "1px solid #3f3f46",
    background: "#27272a",
    color: "#e4e4e7",
    fontSize: 14,
    resize: "vertical",
  },
  button: {
    marginTop: 8,
    padding: "10px 20px",
    borderRadius: 6,
    border: "none",
    background: "#6366f1",
    color: "#fff",
    fontSize: 15,
    fontWeight: 600,
    cursor: "pointer",
  },
  loading: {
    marginTop: 16,
    color: "#facc15",
    fontWeight: 600,
  },
  error: {
    marginTop: 16,
    color: "#ef4444",
    fontWeight: 600,
  },
  results: {
    marginTop: 32,
  },
  resultsTitle: {
    fontSize: 22,
    marginBottom: 8,
  },
  meta: {
    padding: "10px 14px",
    background: "#27272a",
    borderRadius: 6,
    marginBottom: 16,
    fontSize: 14,
  },
  section: {
    marginBottom: 12,
  },
  sectionHeader: {
    cursor: "pointer",
    fontSize: 16,
    fontWeight: 600,
    padding: "8px 12px",
    background: "#27272a",
    borderRadius: 6,
  },
  pre: {
    background: "#09090b",
    padding: 14,
    borderRadius: "0 0 6px 6px",
    overflow: "auto",
    fontSize: 13,
    lineHeight: 1.5,
    maxHeight: 500,
  },
};
