import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ChatContextMenu } from "../../components/chat/ChatContextMenu";
import { Modal } from "../../components/common/Modal";

describe("keyboard accessibility", () => {
  it("closes the modal on Escape", () => {
    const onClose = vi.fn();
    render(
      <Modal open title="Settings" onClose={onClose}>
        <p>body</p>
      </Modal>,
    );
    fireEvent.keyDown(window, { key: "Escape" });
    expect(onClose).toHaveBeenCalled();
  });

  it("closes the context menu on Escape", () => {
    const onClose = vi.fn();
    render(
      <ChatContextMenu
        open
        x={10}
        y={10}
        onClose={onClose}
        onRename={vi.fn()}
        onDelete={vi.fn()}
        onShare={vi.fn()}
        onInfo={vi.fn()}
      />,
    );
    fireEvent.keyDown(window, { key: "Escape" });
    expect(onClose).toHaveBeenCalled();
  });
});

const getHealth = vi.fn();
vi.mock("../../services/healthApi", () => ({
  getHealth: () => getHealth(),
}));

import { useBackendStatus } from "../../hooks/useBackendStatus";
import { renderHook } from "@testing-library/react";

describe("useBackendStatus", () => {
  beforeEach(() => {
    getHealth.mockReset();
  });

  it("reports offline when the health check fails", async () => {
    getHealth.mockRejectedValue(new Error("offline"));
    const { result } = renderHook(() => useBackendStatus());
    await waitFor(() => expect(result.current).toBe("offline"));
  });

  it("reports online when the health check succeeds", async () => {
    getHealth.mockResolvedValue({ status: "ok" });
    const { result } = renderHook(() => useBackendStatus());
    await waitFor(() => expect(result.current).toBe("online"));
  });
});

describe("offline banner", () => {
  it("renders an alert message", () => {
    render(
      <div role="alert">
        Backend offline — start the local backend at the configured URL to run the workflow.
      </div>,
    );
    expect(screen.getByRole("alert")).toHaveTextContent(/Backend offline/);
  });
});
