"use client";

import Link from "next/link";

export function Logo() {
  return (
    <Link href="/" className="flex items-center space-x-3">
      {/* Icon */}
      <div className="relative w-8 h-8">
        <svg
          viewBox="0 0 64 64"
          className="w-full h-full"
          aria-hidden="true"
        >
          <rect x="0" y="0" width="64" height="64" rx="8" fill="#E50012" />
          <rect x="14" y="16" width="36" height="4" fill="#FFFFFF" />
          <rect x="14" y="30" width="28" height="4" fill="#FFFFFF" />
          <rect x="14" y="44" width="20" height="4" fill="#FFFFFF" />
        </svg>
      </div>
      {/* Wordmark */}
      <div className="flex flex-col leading-none">
        <span className="font-display text-sm tracking-[0.18em] uppercase">
          SPECWERK
        </span>
        <span className="text-[10px] text-specwerkBlack/60 uppercase tracking-[0.24em]">
          Studio
        </span>
      </div>
    </Link>
  );
}

