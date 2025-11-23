import type { ReactNode } from "react";

type CardProps = {
  children: ReactNode;
  className?: string;
};

export function Card({ children, className }: CardProps) {
  return (
    <div
      className={[
        "bg-white border border-specwerkLine/80 rounded-panel shadow-panel",
        className,
      ].join(" ")}
    >
      {children}
    </div>
  );
}

type CardHeaderProps = {
  title: string;
  subtitle?: string;
  aside?: ReactNode;
};

export function CardHeader({ title, subtitle, aside }: CardHeaderProps) {
  return (
    <div className="flex items-start justify-between gap-3 border-b border-specwerkLine/60 px-4 py-3">
      <div>
        <h3 className="font-display text-sm uppercase tracking-[0.18em] text-specwerkBlack">
          {title}
        </h3>
        {subtitle && (
          <p className="mt-1 text-xs text-specwerkBlack/70">{subtitle}</p>
        )}
      </div>
      {aside && <div className="flex-shrink-0">{aside}</div>}
    </div>
  );
}

export function CardBody({ children }: { children: ReactNode }) {
  return <div className="px-4 py-3 text-sm">{children}</div>;
}

