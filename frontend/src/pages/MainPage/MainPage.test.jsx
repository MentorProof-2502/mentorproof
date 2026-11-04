import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";
import MainPage from "./MainPage.jsx";

afterEach(cleanup);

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
    fireEvent.click(screen.getByRole("tab", { name: "Программирование" }));

    expect(await screen.findByText("Разобрался с замыканиями в JavaScript — делюсь")).toBeInTheDocument();
    expect(screen.queryByText("Как вы проводите первые 15 минут UX-интервью?")).not.toBeInTheDocument();
  });

  it("показывает понятное пустое состояние для запроса без результатов", async () => {
    renderMainPage();

    fireEvent.change(screen.getByRole("searchbox"), { target: { value: "несуществующая тема" } });

    expect(await screen.findByText("По вашему запросу пока ничего нет")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Сбросить фильтры" }));
    expect(await screen.findByText("Как вы проводите первые 15 минут UX-интервью?")).toBeInTheDocument();
  });
});
