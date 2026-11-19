import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import SiteHeader from "./SiteHeader.jsx";

afterEach(cleanup);

describe("SiteHeader", () => {
  it("показывает гостевую ссылку входа", () => {
    render(<SiteHeader />);

    expect(screen.getByRole("link", { name: "Войти" })).toBeInTheDocument();
  });

  it("ведёт гостя на страницу о проекте и показывает метку бета", () => {
    render(<SiteHeader />);

    expect(screen.getByRole("link", { name: "Репка — на главную" })).toHaveAttribute("href", "/about");
    expect(screen.getByText("бета")).toBeInTheDocument();
  });

  it("ведёт авторизованного пользователя в хабы", () => {
    render(<SiteHeader user={{ displayName: "Иван Петров" }} />);

    expect(screen.getByRole("link", { name: "Репка — на главную" })).toHaveAttribute("href", "/hubs");
  });

  it("показывает имя пользователя, инициалы и счётчик уведомлений", () => {
    render(
      <SiteHeader
        user={{ displayName: "Александра Петрова", avatarUrl: "", unreadCount: 3 }}
      />,
    );

    expect(
      screen.getByRole("link", { name: "Профиль: Александра Петрова" }),
    ).toBeInTheDocument();
    expect(screen.getByText("АП")).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Уведомления, 3 новых" }),
    ).toBeInTheDocument();
    expect(screen.getByText("3")).toBeInTheDocument();
  });

  it("не показывает счётчик при нуле уведомлений", () => {
    render(<SiteHeader user={{ displayName: "Иван Петров", unreadCount: 0 }} />);

    expect(screen.getByRole("button", { name: "Уведомления" })).toBeInTheDocument();
    expect(screen.queryByText("0")).not.toBeInTheDocument();
  });

  it("показывает содержимое слота действий вместо блока пользователя", () => {
    render(
      <SiteHeader>
        <span>слот действий</span>
      </SiteHeader>,
    );

    expect(screen.getByText("слот действий")).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Войти" })).not.toBeInTheDocument();
  });
});
