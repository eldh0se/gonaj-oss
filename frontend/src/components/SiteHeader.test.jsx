import { act, render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi, afterEach } from "vitest";
import SiteHeader from "./SiteHeader.jsx";

afterEach(() => {
  vi.unstubAllGlobals();
});

function renderHeader(props = {}) {
  const onReportIssue = props.onReportIssue ?? (() => {});
  return render(
    <MemoryRouter>
      <SiteHeader {...props} onReportIssue={onReportIssue} />
    </MemoryRouter>
  );
}

describe("SiteHeader", () => {
  it("shows brand, nav, and both feedback actions", () => {
    renderHeader();
    expect(screen.getByRole("link", { name: "Gonaj" }).getAttribute("href")).toBe(
      "/"
    );
    expect(screen.getByRole("link", { name: "About" }).getAttribute("href")).toBe(
      "/about"
    );
    expect(
      screen.getByRole("button", { name: /report issue\/feedback/i })
    ).toBeTruthy();
    expect(
      screen.getByRole("button", { name: /view issue\/feedback status/i })
    ).toBeTruthy();
    // Burger exists in the DOM (CSS hides it on wide screens).
    expect(screen.getByRole("button", { name: /^menu$/i })).toBeTruthy();
  });

  it("toggles the menu and closes on selection or Escape", () => {
    renderHeader();
    const burger = () => screen.getByRole("button", { name: /^menu$/i });
    expect(burger().getAttribute("aria-expanded")).toBe("false");
    expect(screen.queryByRole("navigation", { name: "Menu" })).toBeNull();

    fireEvent.click(burger());
    expect(burger().getAttribute("aria-expanded")).toBe("true");
    expect(screen.getByRole("navigation", { name: "Menu" })).toBeTruthy();

    // Selecting the About entry closes the menu.
    fireEvent.click(screen.getAllByRole("link", { name: "About" })[1]);
    expect(screen.queryByRole("navigation", { name: "Menu" })).toBeNull();
    expect(burger().getAttribute("aria-expanded")).toBe("false");

    // Escape closes the menu.
    fireEvent.click(burger());
    expect(screen.getByRole("navigation", { name: "Menu" })).toBeTruthy();
    fireEvent.keyDown(document, { key: "Escape" });
    expect(screen.queryByRole("navigation", { name: "Menu" })).toBeNull();
  });

  it("closes the menu when leaving the mobile viewport", () => {
    const listeners = {};
    const query = {
      matches: true,
      addEventListener: (type, fn) => {
        listeners[type] = fn;
      },
      removeEventListener: vi.fn(),
    };
    vi.stubGlobal(
      "matchMedia",
      vi.fn(() => query)
    );
    renderHeader();
    fireEvent.click(screen.getByRole("button", { name: /^menu$/i }));
    expect(screen.getByRole("navigation", { name: "Menu" })).toBeTruthy();
    query.matches = false;
    act(() => {
      listeners.change({ matches: false });
    });
    expect(screen.queryByRole("navigation", { name: "Menu" })).toBeNull();
  });

  it("keeps Report outside the menu and forwards clicks", () => {
    const onReportIssue = vi.fn();
    const { container } = renderHeader({ onReportIssue });
    const actions = container.querySelector(".gonaj-header-actions");
    expect(actions.textContent).toMatch(/report issue\/feedback/i);
    expect(actions.textContent).toMatch(/view issue\/feedback status/i);
    fireEvent.click(
      screen.getByRole("button", { name: /report issue\/feedback/i })
    );
    expect(onReportIssue).toHaveBeenCalledTimes(1);
  });
});
