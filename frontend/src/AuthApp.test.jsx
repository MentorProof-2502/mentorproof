import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import AuthApp from "./AuthApp";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import { AuthProvider, useAuth } from "./context/AuthContext.jsx";

afterEach(() => {
  cleanup();
  localStorage.clear();
  vi.restoreAllMocks();
});

function openRegistration() {
  render(<AuthApp />);
  fireEvent.click(screen.getByRole("button", { name: "Создать аккаунт" }));
}

function AuthStatusProbe() {
  const { isAuthenticated, user } = useAuth();
  return (
    <div>
      <span>{isAuthenticated ? "authenticated" : "guest"}</span>
      {user?.displayName && <span>{user.displayName}</span>}
    </div>
  );
}

describe("AuthApp", () => {
  it("проверяет ограничения регистрации из backend-контракта и совпадение паролей", () => {
    openRegistration();
    fireEvent.change(screen.getByLabelText("Имя или псевдоним"), { target: { value: "Тест" } });
    fireEvent.change(screen.getByLabelText("Email"), { target: { value: "test@example.com" } });
    fireEvent.change(screen.getByLabelText("Пароль"), { target: { value: "1" } });
    fireEvent.change(screen.getByLabelText("Подтверждение пароля"), {
      target: { value: "different-pass" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Зарегистрироваться" }));

    expect(screen.getByText("Пароль должен содержать от 8 до 128 символов")).toBeInTheDocument();
    expect(screen.getByText("Пароли не совпадают")).toBeInTheDocument();
    expect(screen.getByText("Необходимо принять условия использования")).toBeInTheDocument();
  });

  it("регистрирует пользователя и сохраняет токены через API и AuthContext", async () => {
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

    render(
      <AuthProvider>
        <AuthApp initialMode="register" navigate={navigate} />
        <AuthStatusProbe />
      </AuthProvider>,
    );
    fireEvent.change(screen.getByLabelText("Имя или псевдоним"), { target: { value: "Александра" } });
    fireEvent.change(screen.getByLabelText("Email"), { target: { value: "alex@example.com" } });
    fireEvent.change(screen.getByLabelText("Пароль"), { target: { value: "secure-pass" } });
    fireEvent.change(screen.getByLabelText("Подтверждение пароля"), {
      target: { value: "secure-pass" },
    });
    fireEvent.click(screen.getByLabelText(/Я принимаю условия использования/));
    fireEvent.click(screen.getByRole("button", { name: "Зарегистрироваться" }));

    await waitFor(() => {
      expect(screen.getByRole("status")).toHaveTextContent("Аккаунт создан");
    });

    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(localStorage.getItem("accessToken")).toBe("access-123");
    expect(localStorage.getItem("refreshToken")).toBe("refresh-456");
    expect(screen.getByText("authenticated")).toBeInTheDocument();
    expect(navigate).toHaveBeenCalledWith("/profile");
  });

  it("отображает ошибку 409 EMAIL_ALREADY_EXISTS под полем email", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: false,
      status: 409,
      json: async () => ({
        error: {
          code: "EMAIL_ALREADY_EXISTS",
          message: "Пользователь с таким email уже зарегистрирован",
        },
      }),
    });

    render(<AuthApp initialMode="register" />);
    fireEvent.change(screen.getByLabelText("Имя или псевдоним"), { target: { value: "Алекс" } });
    fireEvent.change(screen.getByLabelText("Email"), { target: { value: "dup@example.com" } });
    fireEvent.change(screen.getByLabelText("Пароль"), { target: { value: "secure-pass" } });
    fireEvent.change(screen.getByLabelText("Подтверждение пароля"), {
      target: { value: "secure-pass" },
    });
    fireEvent.click(screen.getByLabelText(/Я принимаю условия использования/));
    fireEvent.click(screen.getByRole("button", { name: "Зарегистрироваться" }));

    await waitFor(() => {
      expect(
        screen.getByText("Пользователь с таким email уже зарегистрирован"),
      ).toBeInTheDocument();
    });
  });

  it("открывает регистрацию напрямую для маршрута /register", () => {
    render(<AuthApp initialMode="register" />);

    expect(screen.getByRole("heading", { name: "Начнём с знакомства" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Зарегистрироваться" })).toBeInTheDocument();
  });

  it("ProtectedRoute перенаправляет неавторизованного пользователя на /login", async () => {
    const navigate = vi.fn();

    render(
      <AuthProvider>
        <ProtectedRoute navigate={navigate}>
          <div>Приватный контент</div>
        </ProtectedRoute>
      </AuthProvider>,
    );

    await waitFor(() => {
      expect(navigate).toHaveBeenCalledWith("/login");
    });
    expect(screen.queryByText("Приватный контент")).not.toBeInTheDocument();
  });
});

