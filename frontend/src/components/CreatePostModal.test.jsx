import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import CreatePostModal from "./CreatePostModal.jsx";

afterEach(() => {
  cleanup();
  localStorage.clear();
  vi.restoreAllMocks();
});

function jsonResponse(body, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  };
}

describe("CreatePostModal", () => {
  it("загружает хабы и навыки и отправляет публикацию по контракту API", async () => {
    const onClose = vi.fn();
    const onCreated = vi.fn();
    const fetchMock = vi.spyOn(globalThis, "fetch").mockImplementation(async (url, options = {}) => {
      const path = String(url);

      if (path.endsWith("/categories")) {
        return jsonResponse([{ id: "cat-1", name: "Программирование" }]);
      }

      if (path.includes("/skills")) {
        return jsonResponse({ items: [{ id: "skill-1", name: "React" }] });
      }

      if (path.endsWith("/posts") && options.method === "POST") {
        return jsonResponse({ id: "post-1" }, 201);
      }

      return jsonResponse({ error: { message: "Неожиданный запрос" } }, 500);
    });

    render(<CreatePostModal onClose={onClose} onCreated={onCreated} />);

    expect(await screen.findByRole("option", { name: "Программирование" })).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText("Хаб"), { target: { value: "cat-1" } });
    fireEvent.change(screen.getByLabelText("Навык"), { target: { value: "React" } });
    fireEvent.click(await screen.findByRole("button", { name: "React" }));
    fireEvent.change(screen.getByLabelText("Заголовок"), {
      target: { value: "Как начать с React" },
    });
    fireEvent.change(screen.getByLabelText("Текст публикации"), {
      target: { value: "Ищу наставника для первого проекта." },
    });
    fireEvent.click(screen.getByRole("button", { name: "Опубликовать" }));

    await waitFor(() => {
      expect(onCreated).toHaveBeenCalledWith({ id: "post-1" });
    });

    const postCall = fetchMock.mock.calls.find(([url]) => String(url).endsWith("/posts"));
    expect(postCall?.[1]).toMatchObject({ method: "POST" });
    expect(JSON.parse(postCall?.[1].body)).toEqual({
      categoryId: "cat-1",
      skillId: "skill-1",
      title: "Как начать с React",
      content: "Ищу наставника для первого проекта.",
    });
    expect(onClose).toHaveBeenCalled();
  });

  it("не отправляет форму без выбранного навыка", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      jsonResponse([{ id: "cat-1", name: "Программирование" }]),
    );

    render(<CreatePostModal onClose={vi.fn()} />);

    await screen.findByRole("option", { name: "Программирование" });
    fireEvent.change(screen.getByLabelText("Хаб"), { target: { value: "cat-1" } });
    fireEvent.change(screen.getByLabelText("Заголовок"), {
      target: { value: "Заголовок" },
    });
    fireEvent.change(screen.getByLabelText("Текст публикации"), {
      target: { value: "Текст" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Опубликовать" }));

    expect(await screen.findByText("Выберите навык из списка")).toBeInTheDocument();
  });

  it("сбрасывает выбранный навык при смене хаба", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (url) => {
      if (String(url).endsWith("/categories")) {
        return jsonResponse([
          { id: "cat-1", name: "Программирование" },
          { id: "cat-2", name: "Математика" },
        ]);
      }
      if (String(url).includes("/skills")) {
        return jsonResponse({ items: [{ id: "skill-1", name: "React" }] });
      }
      return jsonResponse({}, 404);
    });

    render(<CreatePostModal onClose={vi.fn()} />);
    await screen.findByRole("option", { name: "Программирование" });
    fireEvent.change(screen.getByLabelText("Хаб"), { target: { value: "cat-1" } });
    fireEvent.change(screen.getByLabelText("Навык"), { target: { value: "React" } });
    fireEvent.click(await screen.findByRole("button", { name: "React" }));
    expect(screen.getByLabelText("Навык")).toHaveValue("React");

    fireEvent.change(screen.getByLabelText("Хаб"), { target: { value: "cat-2" } });
    expect(screen.getByLabelText("Навык")).toHaveValue("");
  });
});
