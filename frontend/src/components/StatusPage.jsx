import { useRef, useState } from "react";
import SiteHeader from "./SiteHeader.jsx";
import { getFeedbackStatus } from "../api/feedback.js";

function formatDate(iso) {
  const parsed = new Date(iso);
  if (Number.isNaN(parsed.getTime())) return iso;
  return parsed.toLocaleDateString();
}

export default function StatusPage({ onReportIssue = () => {} }) {
  const [reference, setReference] = useState("");
  const [state, setState] = useState({ kind: "idle" });
  const pendingRef = useRef(false);

  async function handleLookup(event) {
    event?.preventDefault?.();
    const trimmed = reference.trim();
    if (!trimmed) {
      setState({
        kind: "error",
        message: "A feedback reference is required to check a status.",
        retryable: false,
      });
      return;
    }
    if (pendingRef.current) return;
    pendingRef.current = true;
    setState({ kind: "loading" });
    try {
      const data = await getFeedbackStatus({ reference: trimmed });
      setState({ kind: "result", data });
    } catch (err) {
      const status = err?.status ?? 0;
      setState({
        kind: "error",
        message:
          err?.detail ??
          err?.message ??
          "Your status could not be checked right now. Please try again later.",
        retryable: status === 0 || status === 429 || status >= 500,
      });
    } finally {
      pendingRef.current = false;
    }
  }

  const loading = state.kind === "loading";

  return (
    <div className="gonaj-page">
      <SiteHeader onReportIssue={onReportIssue} />
      <main className="gonaj-status">
        <h1>Feedback status</h1>
        <p>
          Enter the reference from your report receipt to see its review
          status. No login needed.
        </p>
        <form onSubmit={handleLookup}>
          <label htmlFor="feedback-reference">Feedback reference</label>
          <input
            id="feedback-reference"
            type="text"
            autoComplete="off"
            placeholder="FB-XXXXXXXX"
            value={reference}
            onChange={(event) => setReference(event.target.value)}
          />
          <button type="submit" disabled={loading} aria-label="Check status">
            {loading ? "Checking…" : "Check status"}
          </button>
        </form>

        {state.kind === "loading" && (
          <p role="status">Checking your reference…</p>
        )}

        {state.kind === "result" && (
          <section aria-label="Feedback status result">
            <p>
              Reports are staged for human review and are not verified yet.
            </p>
            <dl className="gonaj-status-result">
              <dt>Reference</dt>
              <dd>{state.data.reference}</dd>
              <dt>Status</dt>
              <dd>{state.data.display_status}</dd>
              <dt>Category</dt>
              <dd>{state.data.category}</dd>
              <dt>Submitted</dt>
              <dd>{formatDate(state.data.submitted_at)}</dd>
              <dt>Your message</dt>
              <dd>
                <blockquote>{state.data.excerpt}</blockquote>
              </dd>
              <dt>Curator response</dt>
              <dd>
                {state.data.public_response ? (
                  <p>{state.data.public_response}</p>
                ) : (
                  <p>No curator message yet.</p>
                )}
              </dd>
            </dl>
          </section>
        )}

        {state.kind === "error" && (
          <div>
            <p role="alert">{state.message}</p>
            {state.retryable && (
              <button type="button" onClick={handleLookup}>
                Try again
              </button>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
