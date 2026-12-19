import { render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi, afterEach } from "vitest";
import StatusPage from "./StatusPage.jsx";

afterEach(() => {
  vi.unstubAllGlobals();
});

function renderPage(props = {}) {
  const onReportIssue = props.onReportIssue ?? (() => {});
  return render(
    <MemoryRouter>
      <StatusPage {...props} onReportIssue={onReportIssue} />
    </MemoryRouter>
  );
}

const hit = {
  reference: "FB-AB12CD34",
  display_status: "In review",
  category: "incorrect",
  submitted_at: "2026-12-12T10:00:00Z",
  excerpt: "The evening trip skips Kaloor stop on weekdays",
  public_response: "We checked; the evening trip is restored.",
};

function stubFetch(handler) {
  const fetch = vi.fn(handler);
  vi.stubGlobal("fetch", fetch);
  return fetch;
}

function fillAndSubmit(reference) {
  fireEvent.change(screen.getByLabelText(/reference/i), {
    target: { value: reference },
  });
  fireEvent.click(screen.getByRole("button", { name: /check status/i }));
}

describe("StatusPage", () => {
  it("shares the site header with navigation and both action buttons", () => {
    const onReportIssue = vi.fn();
    renderPage({ onReportIssue });
    expect(screen.getByRole("link", { name: "Gonaj" }).getAttribute("href")).toBe(
      "/"
    );
    expect(screen.getByRole("link", { name: "About" }).getAttribute("href")).toBe(
      "/about"
    );
    fireEvent.click(
      screen.getByRole("button", { name: /report issue\/feedback/i })
    );
    expect(onReportIssue).toHaveBeenCalledTimes(1);
    expect(
      screen.getByRole("button", { name: /view issue\/feedback status/i })
    ).toBeTruthy();
  });

  it("requires a reference before looking anything up", async () => {
    const fetch = stubFetch(async () => {
      throw new Error("must not fetch");
    });
    renderPage();
    fillAndSubmit("   ");
    expect(await screen.findByText(/reference is required/i)).toBeTruthy();
    expect(fetch).not.toHaveBeenCalled();
  });

  it("posts the trimmed reference and renders the result", async () => {
    const fetch = stubFetch(async (url, init) => ({
      ok: true,
      json: async () => hit,
    }));
    renderPage();
    fillAndSubmit("  fb-ab12cd34  ");
    expect(await screen.findByText("FB-AB12CD34")).toBeTruthy();
    expect(screen.getByText("In review")).toBeTruthy();
    expect(screen.getByText(/incorrect/)).toBeTruthy();
    expect(screen.getByText(/evening trip skips Kaloor/)).toBeTruthy();
    expect(screen.getByText(/evening trip is restored/)).toBeTruthy();
    expect(fetch.mock.calls[0][0]).toBe("/api/v1/feedback/lookup/");
    expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
      reference: "fb-ab12cd34",
    });
  });

  it("renders the backend worded status verbatim, including Closed", async () => {
    stubFetch(async () => ({
      ok: true,
      json: async () => ({ ...hit, display_status: "Closed" }),
    }));
    renderPage();
    fillAndSubmit("FB-AB12CD34");
    expect(await screen.findByText("Closed")).toBeTruthy();
    expect(screen.queryByText("resolved")).not.toBeTruthy();
    expect(screen.queryByText("dismissed")).not.toBeTruthy();
  });

  it("shows the no-message-yet state when the response is null", async () => {
    stubFetch(async () => ({
      ok: true,
      json: async () => ({ ...hit, public_response: null }),
    }));
    renderPage();
    fillAndSubmit("FB-AB12CD34");
    expect(await screen.findByText(/no curator message yet/i)).toBeTruthy();
  });

  it("explains malformed and unknown references plainly", async () => {
    stubFetch(async () => ({
      ok: false,
      status: 400,
      json: async () => ({ detail: "Expected FB-XXXXXXXX, for example FB-AB12CD34." }),
    }));
    renderPage();
    fillAndSubmit("bogus");
    expect(await screen.findByText(/FB-XXXXXXXX/)).toBeTruthy();
  });

  it("keeps the typed reference and offers retry on failure", async () => {
    stubFetch(async () => {
      throw new TypeError("network down");
    });
    renderPage();
    fillAndSubmit("FB-AB12CD34");
    expect(await screen.findByRole("button", { name: /try again/i })).toBeTruthy();
    expect(screen.getByLabelText(/reference/i).value).toBe("FB-AB12CD34");
  });

  it("blocks a second lookup while one is in flight", async () => {
    let release;
    const gate = new Promise((resolve) => {
      release = resolve;
    });
    const fetch = stubFetch(() => gate.then(() => ({
      ok: true,
      json: async () => hit,
    })));
    renderPage();
    fillAndSubmit("FB-AB12CD34");
    expect(screen.getByRole("button", { name: /check status/i }).disabled).toBe(true);
    release();
    expect(await screen.findByText("FB-AB12CD34")).toBeTruthy();
    expect(fetch).toHaveBeenCalledTimes(1);
  });
});

describe("StatusPage unverified notice", () => {
  it("labels results as staged and not verified yet", async () => {
    stubFetch(async () => ({ ok: true, json: async () => hit }));
    renderPage();
    fillAndSubmit("FB-AB12CD34");
    expect(
      await screen.findByText(/staged for human review/i)
    ).toBeTruthy();
  });
});
