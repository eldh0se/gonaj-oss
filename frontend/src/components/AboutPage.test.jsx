import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import AboutPage from "./AboutPage.jsx";

function renderAbout() {
  return render(
    <MemoryRouter>
      <AboutPage />
    </MemoryRouter>
  );
}

describe("AboutPage legal sections", () => {
  it("exposes Code, Data, and Brand sections with stable anchors", () => {
    renderAbout();
    expect(document.getElementById("code-license")).toBeTruthy();
    expect(document.getElementById("data-licenses")).toBeTruthy();
    expect(document.getElementById("brand")).toBeTruthy();
    expect(
      screen.getByRole("heading", { name: /code license/i })
    ).toBeTruthy();
    expect(
      screen.getByRole("heading", { name: /data licenses/i })
    ).toBeTruthy();
    expect(screen.getByRole("heading", { name: /brand/i })).toBeTruthy();
  });

  it("links the full data-licenses document as an external link", () => {
    renderAbout();
    const link = screen.getByRole("link", { name: /DATA_LICENSES\.md/i });
    expect(link.getAttribute("href")).toContain("DATA_LICENSES.md");
    expect(link.getAttribute("target")).toBe("_blank");
  });

  it("states the MIT-code-only and fork-rename terms", () => {
    renderAbout();
    expect(screen.getByText(/MIT-licensed, covering code only/i)).toBeTruthy();
    expect(screen.getByText(/must use a different name and logo/i)).toBeTruthy();
  });
});
