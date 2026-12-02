import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import FeedSidebar from "./FeedSidebar.jsx";

const skills = [
  { id: "javascript", name: "JavaScript" },
  { id: "sql", name: "SQL" },
];

afterEach(cleanup);

describe("FeedSidebar", () => {
  it("отображает персональную панель и передаёт выбор навыка", () => {
    const onSkillChange = vi.fn();
    const onBrowseSessions = vi.fn();

    render(
      <FeedSidebar
        user={{ displayName: "Алексей Морозов" }}
        skills={skills}
        activeSkill="all"
        onSkillChange={onSkillChange}
        onReset={vi.fn()}
        onBrowseSessions={onBrowseSessions}
      />,
    );

    expect(screen.getByRole("complementary", { name: "Моё пространство" })).toBeInTheDocument();
    expect(screen.getByText("Алексей Морозов")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "JavaScript" }));
    expect(onSkillChange).toHaveBeenCalledWith("javascript");

    fireEvent.click(screen.getByRole("button", { name: "Посмотреть занятия" }));
    expect(onBrowseSessions).toHaveBeenCalledOnce();
  });
});
