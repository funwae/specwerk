export function Metric({
  label,
  value,
  muted,
}: {
  label: string;
  value: string | number;
  muted?: boolean;
}) {
  return (
    <div className="space-y-0.5">
      <div className="text-[10px] uppercase tracking-[0.18em] text-specwerkBlack/60">
        {label}
      </div>
      <div
        className={[
          "text-base font-medium",
          muted ? "text-specwerkBlack/60" : "text-specwerkBlack",
        ].join(" ")}
      >
        {value}
      </div>
    </div>
  );
}

