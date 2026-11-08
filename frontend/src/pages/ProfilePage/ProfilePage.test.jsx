import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import ProfilePage from "./ProfilePage.jsx";

afterEach(() => {
  cleanup();
  localStorage.clear();
  vi.restoreAllMocks();
});

describe("ProfilePage", () => {
  it("перенаправляет гостя с личного профиля на страницу входа", async () => {
    const navigate = vi.fn();

    render(<ProfilePage navigate={navigate} />);

    await waitFor(() => {
      expect(navigate).toHaveBeenCalledWith("/login");
    });
    expect(screen.queryByRole("heading", { name: "Александра Петрова" })).not.toBeInTheDocument();
  });

  it("показывает профиль без постоянной роли и три вида репутации", async () => {
    localStorage.setItem("accessToken", "token-123");
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({
        userId: "u-1",
        displayName: "Александра Петрова",
        avatarUrl: null,
        bio: "Развиваюсь в интерфейсах",
        location: "Москва",
        skills: [
          { name: "React", averageScore: 4.8, isExpertVerified: true },
        ],
        softSkills: { averageScore: 4.7, reviewsCount: 9 },
        karma: 128,
        stats: { completedSessionsCount: 12, reviewsCount: 9, uniqueLearnersCount: 8 },
      }),
    });

    render(<ProfilePage />);

    await waitFor(() => {
      expect(screen.getByRole("heading", { name: "Александра Петрова" })).toBeInTheDocument();
    });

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

  it("загружает и обновляет профиль через API при наличии токена", async () => {
    localStorage.setItem("accessToken", "token-123");

    const fetchMock = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({
          userId: "u-1",
          displayName: "Иван Смирнов",
          avatarUrl: null,
          bio: "Изучаю Python и FastAPI",
          location: "Казань",
        }),
      })
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({
          userId: "u-1",
          displayName: "Алекс Петров",
          avatarUrl: null,
          bio: "Изучаю Python и FastAPI",
          location: "Казань",
        }),
      });

    render(<ProfilePage />);

    await waitFor(() => {
      expect(screen.getByRole("heading", { name: "Иван Смирнов" })).toBeInTheDocument();
    });

    fireEvent.click(screen.getByRole("button", { name: "Редактировать профиль" }));
    fireEvent.change(screen.getByLabelText("Имя"), { target: { value: "Алекс Петров" } });
    fireEvent.click(screen.getByRole("button", { name: "Сохранить" }));

    await waitFor(() => {
      expect(screen.getByRole("heading", { name: "Алекс Петров" })).toBeInTheDocument();
    });
    expect(screen.getByRole("status")).toHaveTextContent("Изменения профиля сохранены");
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it("не показывает редактирование в публичном профиле", () => {
    render(<ProfilePage isOwnProfile={false} />);
    expect(screen.queryByRole("button", { name: "Редактировать профиль" })).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Предложить занятие" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Написать" })).toBeInTheDocument();
  });

  it("завершает локальный выход и переходит на главную при ошибке backend", async () => {
    localStorage.setItem("accessToken", "token-123");
    localStorage.setItem("refreshToken", "refresh-456");
    const navigate = vi.fn();
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({
          userId: "u-1",
          displayName: "Иван Смирнов",
          avatarUrl: null,
          bio: "Изучаю Python",
          location: "Казань",
        }),
      })
      .mockRejectedValueOnce(new TypeError("Network error"));

    render(<ProfilePage navigate={navigate} />);
    await screen.findByRole("heading", { name: "Иван Смирнов" });
    fireEvent.click(screen.getByRole("button", { name: "Выйти" }));

    await waitFor(() => {
      expect(navigate).toHaveBeenCalledWith("/");
    });
    expect(localStorage.getItem("accessToken")).toBeNull();
    expect(localStorage.getItem("refreshToken")).toBeNull();
  });
});
