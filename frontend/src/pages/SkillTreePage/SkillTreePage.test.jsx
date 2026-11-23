import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

vi.mock("@xyflow/react", async () => {
  const React = await import("react");
  return {
    Background: () => null,
    Controls: () => null,
    Handle: () => null,
    Position: { Bottom: "bottom", Top: "top" },
    ReactFlow: ({ nodes, nodeTypes }) => (
      <div>{nodes.map((node) => {
        const Node = nodeTypes[node.type];
        return Node ? <Node key={node.id} data={node.data} /> : null;
      })}</div>
    ),
    useEdgesState: (initial) => React.useState(initial).concat(vi.fn()),
    useNodesState: (initial) => React.useState(initial).concat(vi.fn()),
  };
});

import SkillTreePage from "./SkillTreePage.jsx";

afterEach(() => {
  vi.restoreAllMocks();
});

function response(data) {
  return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(data) });
}

describe("SkillTreePage", () => {
  it("строит карту из категорий и навыков API", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation((input) => {
      const path = new URL(String(input)).pathname;
      if (path.endsWith("/categories")) {
        return response([{ id: "category-1", name: "Программирование", parentId: null }]);
      }
      if (path.endsWith("/skills")) {
        return response({
          items: [{
            id: "skill-1",
            category: { id: "category-1", name: "Программирование" },
            name: "Python",
            description: "Язык программирования",
          }],
        });
      }
      return response({});
    });

    render(<MemoryRouter><SkillTreePage /></MemoryRouter>);

    expect(await screen.findByRole("button", { name: /программирование/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /программирование/i }));
    fireEvent.click(await screen.findByRole("button", { name: /python/i }));
    expect(screen.getByRole("heading", { name: "Python" })).toBeInTheDocument();
    expect(screen.getByText("Язык программирования")).toBeInTheDocument();
  });
});
