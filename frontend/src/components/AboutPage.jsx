import { Link } from "react-router-dom";

// Static project explainer (018-about-page). No data fetching, no state,
// no login: renders identically for every anonymous visitor.
export default function AboutPage() {
  return (
    <div className="gonaj-page">
      <header className="gonaj-header">
        <h1 className="gonaj-title">
          <Link to="/">Gonaj</Link>
        </h1>
        <nav aria-label="Site">
          <Link to="/about" aria-current="page">
            About
          </Link>
        </nav>
      </header>

      <main className="gonaj-about">
        <article aria-labelledby="about-heading">
          <h2 id="about-heading">About Gonaj</h2>
          <p>
            <strong>Gonaj</strong> — short for &ldquo;Go on a
            journey&rdquo; — is an open-source public-transport
            information project, initially focused on the Kochi and
            Greater Cochin region of Kerala, India. It exists to make
            public-transport information easier to discover and
            understand: pick an origin and a destination and see the
            available public-transport options, with schedule
            information where it exists.
          </p>

          <h3>What you can do today</h3>
          <ul>
            <li>Browse public-transport stops and routes on a map.</li>
            <li>
              Search for direct transport options between two stops
              (Journey tab).
            </li>
            <li>
              Report discrepancies such as a wrong route, a missing
              stop, or a route not operating.
            </li>
          </ul>

          <h3>What Gonaj is not (yet)</h3>
          <ul>
            <li>No user accounts or login — the site is usable anonymously.</li>
            <li>No realtime vehicle tracking.</li>
            <li>No multimodal journey planning.</li>
            <li>No mobile app; the website is the product.</li>
            <li>
              Schedule features appear only where schedule data exists;
              nothing is invented or fabricated.
            </li>
          </ul>

          <h3>Data and privacy</h3>
          <p>
            Gonaj keeps its own map of stops and routes, built from
            OpenStreetMap snapshots whose source and import history are
            recorded, so corrections can build on evidence. The site
            collects no accounts and no tracking — only minimal
            aggregate counts needed to judge whether the product is
            useful.
          </p>

          <h3 id="code-license">Code license</h3>
          <p>
            The software is MIT-licensed, covering code only. See the
            repository license and data-licenses document for details.
          </p>

          <h3 id="data-licenses">Data licenses</h3>
          <p>
            Base map and stop geometry come from OpenStreetMap under
            ODbL 1.0 (credited on every map); schedule and
            crowdsourced layers stay separate and link by reference
            only. Submitted corrections are shared under CC0 1.0 (or a
            fallback reuse grant) and stay staged for human review.
            Full terms live in{" "}
            <a
              href="https://github.com/eldh0se/gonaj-oss/blob/main/DATA_LICENSES.md"
              target="_blank"
              rel="noopener noreferrer"
            >
              DATA_LICENSES.md (external link)
            </a>
            .
          </p>

          <h3 id="brand">Brand</h3>
          <p>
            The Gonaj name and logo are not covered by the MIT license.
            Forks and redeployments must use a different name and logo.
          </p>

          <h3>Source code</h3>
          <p>
            Gonaj is open source. Find the code, documentation, and
            contribution pointers on GitHub:{" "}
            <a
              href="https://github.com/eldh0se/gonaj-oss"
              target="_blank"
              rel="noopener noreferrer"
            >
              Gonaj on GitHub (external link)
            </a>
            .
          </p>
        </article>
      </main>
    </div>
  );
}
