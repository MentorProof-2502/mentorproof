import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import AuthApp from "./AuthApp";

afterEach(() => {
  cleanup();
  localStorage.clear();
  vi.restoreAllMocks();
});

function openRegistration() {
  render(<AuthApp />);
  fireEvent.click(screen.getByRole("button", { name: "Создать аккаунт" }));
}

describe("AuthApp", () => {
  it("проверяет ограничения регистрации из backend-контракта", () => {
    openRegistration();
    fireEvent.change(screen.getByLabelText("Имя или псевдоним"), { target: { value: "Тест" } });
    fireEvent.change(screen.getByLabelText("Email"), { target: { value: "test@example.com" } });
    fireEvent.change(screen.getByLabelText("Пароль"), { target: { value: "1" } });
    fireEvent.click(screen.getByRole("button", { name: "Зарегистрироваться" }));

    expect(screen.getByText("Пароль должен содержать от 8 до 128 символов")).toBeInTheDocument();
    expect(screen.getByText("Необходимо принять условия использования")).toBeInTheDocument();
  });

  it("регистрирует пользователя и сохраняет токены через API", async () => {
    const navigate = vi.fn();
    const fetchMock = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValueOnce({
        ok: true,
        status: 201,
        json: async () => ({
          user: { id: "u-1", email: "alex@example.com", displayName: "Александра" },
        }),
      })
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({
          accessToken: "access-123",
          refreshToken: "refresh-456",
          tokenType: "Bearer",
          expiresIn: 900,
          user: { id: "u-1", displayName: "Александра" },
        }),
      });

    render(<AuthApp initialMode="register" navigate={navigate} />);
    fireEvent.change(screen.getByLabelText("Имя или псевдоним"), { target: { value: "Александра" } });
    fireEvent.change(screen.getByLabelText("Email"), { target: { value: "alex@example.com" } });
    fireEvent.change(screen.getByLabelText("Пароль"), { target: { value: "secure-pass" } });
    fireEvent.click(screen.getByLabelText(/Я принимаю условия использования/));
    fireEvent.click(screen.getByRole("button", { name: "Зарегистрироваться" }));

    await waitFor(() => {
      expect(screen.getByRole("status")).toHaveTextContent("Аккаунт создан");
    });

    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(localStorage.getItem("accessToken")).toBe("access-123");
    expect(localStorage.getItem("refreshToken")).toBe("refresh-456");
    expect(navigate).toHaveBeenCalledWith("/profile");
  });

  it("открывает регистрацию напрямую для маршрута /register", () => {
    render(<AuthApp initialMode="register" />);

    expect(screen.getByRole("heading", { name: "Начнём с знакомства" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Зарегистрироваться" })).toBeInTheDocument();
  });
});
