// One thing in a list, with what it earns or costs and a button.
import type { ReactNode } from "react";

export default function Row(props: {
  icon: ReactNode;
  title: string;
  detail: string;
  action: string;
  disabled?: boolean;
  onAction: () => void;
}) {
  return (
    <li className="flex items-center gap-3 rounded-lg border-2 border-foreground bg-card p-3">
      <span className="shrink-0 text-primary">{props.icon}</span>
      <div className="min-w-0 flex-1">
        <p className="font-semibold leading-tight">{props.title}</p>
        <p className="text-xs text-muted-foreground tabular-nums">{props.detail}</p>
      </div>
      <button
        onClick={props.onAction}
        disabled={props.disabled}
        className="game-btn shrink-0 bg-primary px-3 text-primary-foreground disabled:opacity-50"
      >
        {props.action}
      </button>
    </li>
  );
}
