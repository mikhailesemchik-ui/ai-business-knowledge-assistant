import React from "react";

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: "default" | "success" | "warning" | "error" | "info";
  size?: "sm" | "md";
  children: React.ReactNode;
}

const Badge = React.forwardRef<HTMLSpanElement, BadgeProps>(
  ({ variant = "default", size = "md", children, className = "", ...props }, ref) => {
    const baseStyles =
      "inline-flex items-center justify-center font-semibold uppercase tracking-wider rounded-md";

    const variantStyles = {
      default:
        "bg-background-light dark:bg-surface-dark text-text-main border border-border-light dark:border-border-dark",
      success: "bg-success/10 text-success dark:text-success-dark",
      warning: "bg-warning/10 text-warning dark:text-warning-dark",
      error: "bg-error/10 text-error dark:text-error-dark",
      info: "bg-primary/20 text-text-main",
    };

    const sizeStyles = {
      sm: "px-2 py-0.5 text-[10px]",
      md: "px-2 py-1 text-xs",
    };

    return (
      <span
        ref={ref}
        className={`${baseStyles} ${variantStyles[variant]} ${sizeStyles[size]} ${className}`}
        {...props}
      >
        {children}
      </span>
    );
  }
);

Badge.displayName = "Badge";

export default Badge;
