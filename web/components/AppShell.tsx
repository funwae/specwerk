"use client";

import type { ReactNode } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Logo } from "./Logo";

const NAV_ITEMS = [
  { href: "/", label: "Dashboard" },
  { href: "/workflows", label: "Workflows" },
  { href: "/tools", label: "Tools" },
  { href: "/forge", label: "Tool Forge" },
  { href: "/studio", label: "Studio Demo" },
];

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-specwerkLine/70 bg-white/95 backdrop-blur">
        <div className="mx-auto max-w-6xl flex items-center justify-between py-3 px-4">
          <Logo />
          <nav className="hidden md:flex items-center space-x-4 text-xs uppercase tracking-[0.18em]">
            {NAV_ITEMS.map((item) => {
              const active = pathname === item.href || pathname.startsWith(item.href + "/");
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={[
                    "px-2 py-1 border-b-2 transition-colors",
                    active
                      ? "border-specwerkRed text-specwerkBlack"
                      : "border-transparent text-specwerkBlack/60 hover:text-specwerkBlack hover:border-specwerkBlack/20",
                  ].join(" ")}
                >
                  {item.label}
                </Link>
              );
            })}
          </nav>
        </div>
      </header>

      <main className="flex-1">
        <div className="mx-auto max-w-6xl py-6 px-4 space-y-6">
          {children}
        </div>
      </main>

      <footer className="border-t border-specwerkLine/70 bg-white text-[11px] text-specwerkBlack/60">
        <div className="mx-auto max-w-6xl py-3 px-4 flex justify-between items-center">
          <span>© {new Date().getFullYear()} SpecWerk.</span>
          <span className="hidden md:inline">
            Built for people who are done arguing with five LLMs in a trench coat.
          </span>
        </div>
      </footer>
    </div>
  );
}

