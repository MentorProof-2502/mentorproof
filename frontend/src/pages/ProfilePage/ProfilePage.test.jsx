import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import ProfilePage from "./ProfilePage.jsx";

afterEach(cleanup);

describe("ProfilePage", () => {
  it("показывает временные данные пользователя и его навыки", () => {
    render(<ProfilePage />);

    expect(screen.getByRole("heading", { name: "Александра Петрова" })).toBeInTheDocument();
    expect(screen.getByText(/Помогаю начинающим разработчикам/)).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Навыки" })).toBeInTheDocument();
    expect(screen.getByText("React")).toBeInTheDocument();
    expect(screen.getByText("JavaScript")).toBeInTheDocument();
  });

  it("обрабатывает нажатие на кнопку редактирования", () => {
    render(<ProfilePage />);
    fireEvent.click(screen.getByRole("button", { name: "Редактировать профиль" }));

    expect(screen.getByRole("status")).toHaveTextContent("Редактирование профиля будет подключено");
  });
});
