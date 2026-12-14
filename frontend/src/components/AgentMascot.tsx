import { statusClass, type AgentStatus, type MascotFamily } from "../agentWorkspace";

export default function AgentMascot({
  agentKey,
  family,
  status,
  variant = "avatar",
  size,
  className = "",
}: {
  agentKey: string;
  family: MascotFamily;
  status: AgentStatus;
  variant?: "avatar" | "hero";
  size?: number;
  className?: string;
}) {
  const source =
    variant === "hero"
      ? status === "idle"
        ? `/mascots/${family}.gif`
        : `/mascots/states/${family}-${status}.png`
      : `/mascots/portraits/${agentKey}.png`;

  return (
    <span
      className={`aw-mascot aw-mascot-${variant} aw-mascot-${statusClass(status)} ${className}`}
      style={size ? { width: size, height: size } : undefined}
      data-status={status}
    >
      <img src={source} alt="" aria-hidden="true" draggable={false} />
    </span>
  );
}
