import { useEffect } from "react";

import { Button } from "../common/Button";

type ChatContextMenuProps = {
  open: boolean;
  x: number;
  y: number;
  onClose: () => void;
  onRename: () => void;
  onDelete: () => void;
  onShare: () => void;
  onInfo: () => void;
};

export function ChatContextMenu({ open, x, y, onClose, onRename, onDelete, onShare, onInfo }: ChatContextMenuProps): JSX.Element | null {
  useEffect(() => {
    if (!open) {
      return;
    }
    const close = () => onClose();
    // Attach on the next tick so the same gesture that opened the menu does not
    // immediately close it (the opening contextmenu/click still propagates).
    const timer = window.setTimeout(() => {
      window.addEventListener("click", close);
      window.addEventListener("contextmenu", close);
    }, 0);
    const closeOnEscape = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        onClose();
      }
    };
    window.addEventListener("keydown", closeOnEscape);
    return () => {
      window.clearTimeout(timer);
      window.removeEventListener("click", close);
      window.removeEventListener("contextmenu", close);
      window.removeEventListener("keydown", closeOnEscape);
    };
  }, [onClose, open]);

  if (!open) {
    return null;
  }

  return (
    <div
      className="fixed z-30 min-w-40 rounded-md border border-surface-border bg-surface-panel p-1 shadow-xl"
      style={{ left: x, top: y }}
      role="menu"
      aria-label="Chat actions"
    >
      <Button variant="secondary" className="w-full justify-start text-left" onClick={onRename}>
        Rename
      </Button>
      <Button variant="secondary" className="mt-1 w-full justify-start text-left" onClick={onDelete}>
        Delete
      </Button>
      <Button variant="secondary" className="mt-1 w-full justify-start text-left" onClick={onShare}>
        Share
      </Button>
      <Button variant="secondary" className="mt-1 w-full justify-start text-left" onClick={onInfo}>
        Info
      </Button>
    </div>
  );
}
