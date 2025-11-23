import type { ReactNode } from "react";

export function Pill({
  children,
  tone = "default",
}: {
  children: ReactNode;
  tone?: "default" | "ok" | "warn" | "error";
}) {
  const base =
    "inline-flex items-center px-2 py-0.5 rounded-full text-[10px] uppercase tracking-[0.18em]";
  const toneClass =
    tone === "ok"
      ? "bg-specwerkOk/10 text-specwerkOk border border-specwerkOk/50"
      : tone === "warn"
      ? "bg-amber-100 text-amber-800 border border-amber-300"
      : tone === "error"
      ? "bg-red-100 text-red-700 border border-red-300"
      : "bg-specwerkBlack/5 text-specwerkBlack/70 border border-specwerkBlack/10";

  return <span className={`${base} ${toneClass}`}>{children}</span>;
}

