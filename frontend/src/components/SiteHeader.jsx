import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

// Shared app header: brand + site nav + the paired feedback actions.
// Used by the map page and the status page so navigation never changes
// between routes. On narrow viewports the secondary actions (About,
// status lookup) collapse into a burger menu; Report stays visible.
export default function SiteHeader({ onReportIssue = () => {} }) {
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    if (!menuOpen) return undefined;
    function onKeyDown(event) {
      if (event.key === "Escape") setMenuOpen(false);
    }
    document.addEventListener("keydown", onKeyDown);
    return () => document.removeEventListener("keydown", onKeyDown);
  }, [menuOpen]);

  useEffect(() => {
    // Close any open menu when leaving the mobile viewport (window
    // resize, orientation change, devtools toggle) so the inline items
    // and the dropdown never duplicate each other on wide screens.
    if (typeof window.matchMedia !== "function") return undefined;
    const query = window.matchMedia("(max-width: 48rem)");
    function onChange(event) {
      if (!event.matches) setMenuOpen(false);
    }
    if (typeof query.addEventListener === "function") {
      query.addEventListener("change", onChange);
      return () => query.removeEventListener("change", onChange);
    }
    query.addListener(onChange);
    return () => query.removeListener(onChange);
  }, []);

  function goStatus() {
    setMenuOpen(false);
    navigate("/feedback/status");
  }

  return (
    <header className="gonaj-header">
      <h1 className="gonaj-title">
        <Link to="/">Gonaj</Link>
      </h1>
      <nav aria-label="Site" className="gonaj-nav-inline">
        <Link to="/about">About</Link>
      </nav>
      <div className="gonaj-header-actions">
        <button type="button" onClick={onReportIssue}>
          Report issue/feedback
        </button>
        <button
          type="button"
          className="gonaj-hide-on-mobile"
          onClick={goStatus}
        >
          View issue/feedback status
        </button>
        <button
          type="button"
          className="gonaj-menu-button"
          aria-expanded={menuOpen}
          aria-controls="site-menu"
          aria-label="Menu"
          onClick={() => setMenuOpen((open) => !open)}
        >
          ☰
        </button>
      </div>
      {menuOpen && (
        <nav id="site-menu" aria-label="Menu" className="gonaj-menu-panel">
          <Link to="/about" onClick={() => setMenuOpen(false)}>
            About
          </Link>
          <button type="button" onClick={goStatus}>
            View issue/feedback status
          </button>
        </nav>
      )}
    </header>
  );
}
