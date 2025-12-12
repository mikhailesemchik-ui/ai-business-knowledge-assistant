import React from "react";

export interface InputProps
  extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  icon?: string;
  fullWidth?: boolean;
}

const Input = React.forwardRef<HTMLInputElement, InputProps>(
  (
    {
      label,
      error,
      icon,
      fullWidth = true,
      className = "",
      id,
      ...props
    },
    ref
  ) => {
    const inputId = id || label?.toLowerCase().replace(/\s+/g, "-");

    const baseStyles =
      "block h-12 px-4 rounded-xl border bg-surface-light dark:bg-surface-dark text-text-main placeholder:text-text-secondary focus:outline-none focus:ring-2 focus:ring-primary transition-all";

    const errorStyles = error
      ? "border-error focus:ring-error"
      : "border-border-light dark:border-border-dark";

    const iconStyles = icon ? "pl-12" : "";
    const widthStyles = fullWidth ? "w-full" : "";

    return (
      <div className={fullWidth ? "w-full" : ""}>
        {label && (
          <label
            htmlFor={inputId}
            className="block mb-2 text-sm font-medium text-text-main"
          >
            {label}
          </label>
        )}
        <div className="relative">
          {icon && (
            <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
              <span className="material-symbols-outlined text-text-secondary text-[20px]">
                {icon}
              </span>
            </div>
          )}
          <input
            ref={ref}
            id={inputId}
            className={`${baseStyles} ${errorStyles} ${iconStyles} ${widthStyles} ${className}`}
            {...props}
          />
        </div>
        {error && (
          <p className="mt-1 text-sm text-error flex items-center gap-1">
            <span className="material-symbols-outlined text-[16px]">error</span>
            {error}
          </p>
        )}
      </div>
    );
  }
);

Input.displayName = "Input";

export default Input;
