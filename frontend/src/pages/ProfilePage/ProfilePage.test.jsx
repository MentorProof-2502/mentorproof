import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import ProfilePage from "./ProfilePage.jsx";

afterEach(cleanup);

describe("ProfilePage", () => {
  it("показывает профиль без постоянной роли и три вида репутации", () => {
    render(<ProfilePage />);

    expect(screen.getByRole("heading", { name: "Александра Петрова" })).toBeInTheDocument();
    expect(screen.queryByText("Ментор")).not.toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Навыки и оценки" })).toBeInTheDocument();
    expect(screen.getByText("SOFT SKILLS")).toBeInTheDocument();
    expect(screen.queryByText("Коммуникация")).not.toBeInTheDocument();
    expect(screen.queryByText("Не подтверждено экспертом")).not.toBeInTheDocument();
    expect(screen.getByText("ГЛОБАЛЬНАЯ КАРМА")).toBeInTheDocument();
    expect(screen.getByText("Общая статистика")).toBeInTheDocument();
    expect(screen.getByText("12")).toBeInTheDocument();
    expect(screen.getByText(/завершённых занятий/)).toBeInTheDocument();
    expect(screen.queryByText("7 занятий")).not.toBeInTheDocument();
  });

  it("редактирует личные данные в демонстрационном режиме", () => {
    render(<ProfilePage />);
    fireEvent.click(screen.getByRole("button", { name: "Редактировать профиль" }));
    fireEvent.change(screen.getByLabelText("Имя"), { target: { value: "Алекс Петров" } });
    fireEvent.click(screen.getByRole("button", { name: "Сохранить" }));
    expect(screen.getByRole("heading", { name: "Алекс Петров" })).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("Изменения сохранены");
  });

  it("не показывает редактирование в публичном профиле", () => {
    render(<ProfilePage isOwnProfile={false} />);
    expect(screen.queryByRole("button", { name: "Редактировать профиль" })).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Предложить занятие" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Написать" })).toBeInTheDocument();
  });
});
