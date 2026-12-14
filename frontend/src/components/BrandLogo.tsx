export default function BrandLogo({ size = 32 }: { size?: number }) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 32 32"
      width={size}
      height={size}
      fill="none"
      aria-hidden="true"
      style={{ flexShrink: 0, display: "block" }}
    >
      <rect width="32" height="32" rx="8" fill="#09090B" />
      <rect x="0.5" y="0.5" width="31" height="31" rx="7.5" stroke="#FFFFFF" strokeOpacity="0.1" />
      <path d="M8 23L15 16V23H8Z" fill="#FFFFFF" fillOpacity="0.9" />
      <path d="M13 15L24 8V23H18.5V15.2L13 18.8V15Z" fill="#10B981" />
    </svg>
  );
}
