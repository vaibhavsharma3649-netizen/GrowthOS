import type { ReactNode } from "react";

type Tone = "default" | "success" | "warning" | "danger" | "info" | "simulated" | "verified";

export default function Badge({
  children,
  tone = "default",
  title,
}: {
  children: ReactNode;
  tone?: Tone;
  title?: string;
}) {
  return (
    <span className={`badge badge-${tone}`} title={title}>
      {children}
    </span>
  );
}
