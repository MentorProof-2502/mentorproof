import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import AuthPage from "./AuthPage.jsx";

afterEach(cleanup);

function openRegistration() {
  render(<AuthPage />);
  fireEvent.click(screen.getByRole("button", { name: "Создать аккаунт" }));
}

describe("AuthPage", () => {
  it("не показывает рабочее пространство на странице авторизации", () => {
    render(<AuthPage />);

    expect(
      screen.queryByRole("complementary", { name: "Рабочее пространство" }),
    ).not.toBeInTheDocument();
  });

  it("проверяет ограничения регистрации из backend-контракта", () => {
    openRegistration();
    fireEvent.change(screen.getByLabelText("Имя или псевдоним"), { target: { value: "Тест" } });
    fireEvent.change(screen.getByLabelText("Email"), { target: { value: "test@example.com" } });
    fireEvent.change(screen.getByLabelText("Пароль"), { target: { value: "1" } });
    fireEvent.click(screen.getByRole("button", { name: "Зарегистрироваться" }));

    expect(screen.getByText("Пароль должен содержать от 8 до 128 символов")).toBeInTheDocument();
    expect(screen.getByText("Необходимо принять условия использования")).toBeInTheDocument();
  });

  it("принимает корректно заполненную форму в демонстрационном режиме", () => {
    openRegistration();
    fireEvent.change(screen.getByLabelText("Имя или псевдоним"), { target: { value: "Александра" } });
    fireEvent.change(screen.getByLabelText("Email"), { target: { value: "alex@example.com" } });
    fireEvent.change(screen.getByLabelText("Пароль"), { target: { value: "secure-pass" } });
    fireEvent.click(screen.getByLabelText(/Я принимаю условия Пользовательского соглашения/));
    fireEvent.click(screen.getByRole("button", { name: "Зарегистрироваться" }));

    expect(screen.getByRole("status")).toHaveTextContent("Демо-режим");
  });
});
