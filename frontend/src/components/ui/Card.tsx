import React from "react";

export interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: "default" | "hover" | "clickable";
  padding?: "none" | "sm" | "md" | "lg";
  children: React.ReactNode;
}

const Card = React.forwardRef<HTMLDivElement, CardProps>(
  (
    {
      variant = "default",
      padding = "md",
      children,
      className = "",
      ...props
    },
    ref
  ) => {
    const baseStyles =
      "bg-surface-light dark:bg-surface-dark rounded-2xl border transition-all duration-200";

    const variantStyles = {
      default: "border-transparent shadow-sm",
      hover:
        "border-transparent hover:border-primary/50 shadow-sm hover:shadow-md cursor-default",
      clickable:
        "border-transparent hover:border-primary/50 shadow-sm hover:shadow-md cursor-pointer",
    };

    const paddingStyles = {
      none: "",
      sm: "p-3",
      md: "p-5",
      lg: "p-6",
    };

    return (
      <div
        ref={ref}
        className={`${baseStyles} ${variantStyles[variant]} ${paddingStyles[padding]} ${className}`}
        {...props}
      >
        {children}
      </div>
    );
  }
);

Card.displayName = "Card";

export default Card;
