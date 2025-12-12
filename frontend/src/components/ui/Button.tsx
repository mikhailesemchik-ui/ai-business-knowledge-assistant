import React from "react";

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "ghost" | "danger";
  size?: "sm" | "md" | "lg";
  icon?: React.ReactNode;
  fullWidth?: boolean;
  loading?: boolean;
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  (
    {
      variant = "primary",
      size = "md",
      icon,
      children,
      fullWidth = false,
      loading = false,
      disabled,
      className = "",
      ...props
    },
    ref
  ) => {
    const baseStyles =
      "inline-flex items-center justify-center gap-2 font-bold tracking-wide transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-primary disabled:opacity-50 disabled:cursor-not-allowed";

    const variantStyles = {
      primary:
        "bg-primary hover:bg-primary-hover text-black shadow-sm hover:shadow-md",
      secondary:
        "bg-surface-light dark:bg-surface-dark border border-border-light dark:border-border-dark text-text-main hover:border-text-main dark:hover:border-white",
      ghost:
        "bg-transparent text-text-main hover:bg-background-light dark:hover:bg-surface-dark",
      danger: "bg-error hover:bg-error-dark text-white shadow-sm",
    };

    const sizeStyles = {
      sm: "h-9 px-4 text-sm rounded-full",
      md: "h-12 px-6 text-base rounded-full",
      lg: "h-14 px-8 text-lg rounded-full",
    };

    const widthStyles = fullWidth ? "w-full" : "";

    return (
      <button
        ref={ref}
        disabled={disabled || loading}
        className={`${baseStyles} ${variantStyles[variant]} ${sizeStyles[size]} ${widthStyles} ${className}`}
        {...props}
      >
        {loading ? (
          <>
            <span className="material-symbols-outlined animate-spin text-[20px]">
              progress_activity
            </span>
            <span>{children}</span>
          </>
        ) : (
          <>
            {icon && (
              <span className="material-symbols-outlined text-[20px]">
                {icon}
              </span>
            )}
            <span>{children}</span>
          </>
        )}
      </button>
    );
  }
);

Button.displayName = "Button";

export default Button;
