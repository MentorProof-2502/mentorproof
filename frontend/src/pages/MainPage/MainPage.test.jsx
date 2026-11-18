import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";
import MainPage from "./MainPage.jsx";

afterEach(() => {
  cleanup();
  window.localStorage.clear();
});

function renderMainPage() {
  render(
    <MemoryRouter>
      <MainPage />
    </MemoryRouter>,
  );
}

describe("MainPage", () => {
  it("показывает ленту и фильтрует её по выбранному хабу", async () => {
    renderMainPage();

    expect(await screen.findByText("Как вы проводите первые 15 минут UX-интервью?")).toBeInTheDocument();
    expect(screen.queryByText("Ментор")).not.toBeInTheDocument();
    expect(screen.queryByText("Ученик")).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("tab", { name: "Программирование" }));

    expect(await screen.findByText("Разобрался с замыканиями в JavaScript — делюсь")).toBeInTheDocument();
    expect(screen.queryByText("Как вы проводите первые 15 минут UX-интервью?")).not.toBeInTheDocument();
  });

  it("показывает понятное пустое состояние для запроса без результатов", async () => {
    renderMainPage();

    fireEvent.change(screen.getByRole("searchbox"), { target: { value: "несуществующая тема" } });

    expect(await screen.findByText("Публикаций по выбранным фильтрам пока нет")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Сбросить фильтры" }));
    expect(await screen.findByText("Как вы проводите первые 15 минут UX-интервью?")).toBeInTheDocument();
  });

  it("не показывает левое рабочее меню гостю", async () => {
    renderMainPage();

    await screen.findByText("Как вы проводите первые 15 минут UX-интервью?");
    expect(
      screen.queryByRole("complementary", { name: "Рабочее пространство" }),
    ).not.toBeInTheDocument();
    expect(
      screen.getByRole("complementary", { name: "Дополнительная информация" }),
    ).toBeInTheDocument();
  });

  it("предлагает гостю войти перед созданием вопроса", async () => {
    renderMainPage();

    expect(
      await screen.findByRole("button", { name: "Войти, чтобы задать вопрос" }),
    ).toBeInTheDocument();
  });

  it("показывает гостю вход и регистрацию", async () => {
    renderMainPage();

    expect(await screen.findByRole("link", { name: "Войти" })).toHaveAttribute("href", "/login");
    expect(screen.getByRole("link", { name: "Зарегистрироваться" })).toHaveAttribute("href", "/register");
  });

  it("подгружает следующую порцию публикаций", async () => {
    renderMainPage();

    expect(await screen.findByRole("button", { name: "Показать ещё" })).toBeInTheDocument();
    expect(screen.queryByText("Почему LEFT JOIN иногда увеличивает число строк?")).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Показать ещё" }));
    expect(screen.getByText("Почему LEFT JOIN иногда увеличивает число строк?")).toBeInTheDocument();
  });
});
