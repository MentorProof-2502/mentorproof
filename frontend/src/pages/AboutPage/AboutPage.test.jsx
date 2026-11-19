import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import AboutPage from "./AboutPage.jsx";

describe("AboutPage", () => {
  it("ведёт из hero-блока в ленту хабов", () => {
    render(<MemoryRouter><AboutPage /></MemoryRouter>);

    expect(screen.getByRole("link", { name: "Посмотреть ленту" })).toHaveAttribute("href", "/hubs");
  });
});
