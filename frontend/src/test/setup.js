import "@testing-library/jest-dom/vitest";

class ResizeObserverMock {
  constructor(callback) {
    this.callback = callback;
  }

  observe(target) {
    this.callback([{ target, contentRect: { width: 1200, height: 700 } }]);
  }

  unobserve() {}

  disconnect() {}
}

class DOMMatrixReadOnlyMock {
  multiply() { return this; }

  translate() { return this; }

  scale() { return this; }
}

globalThis.ResizeObserver = ResizeObserverMock;
globalThis.DOMMatrixReadOnly = DOMMatrixReadOnlyMock;
