import type { ButtonHTMLAttributes, ReactNode } from "react";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  children: ReactNode;
}

export function PrimaryButton({ children, className = "", ...props }: ButtonProps) {
  return (
    <button type="button" className={`lp-btn-primary ${className}`.trim()} {...props}>
      {children}
    </button>
  );
}

export function SecondaryButton({ children, className = "", ...props }: ButtonProps) {
  return (
    <button type="button" className={`lp-btn-secondary ${className}`.trim()} {...props}>
      {children}
    </button>
  );
}
