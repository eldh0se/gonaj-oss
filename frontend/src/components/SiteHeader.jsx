import { Link, useNavigate } from "react-router-dom";

// Shared app header: brand + site nav + the paired feedback actions.
// Used by the map page and the status page so navigation never changes
// between routes.
export default function SiteHeader({ onReportIssue = () => {} }) {
  const navigate = useNavigate();
  return (
    <header className="gonaj-header">
      <h1 className="gonaj-title">
        <Link to="/">Gonaj</Link>
      </h1>
      <nav aria-label="Site">
        <Link to="/about">About</Link>
      </nav>
      <div className="gonaj-header-actions">
        <button type="button" onClick={onReportIssue}>
          Report issue/feedback
        </button>
        <button type="button" onClick={() => navigate("/feedback/status")}>
          View issue/feedback status
        </button>
      </div>
    </header>
  );
}
