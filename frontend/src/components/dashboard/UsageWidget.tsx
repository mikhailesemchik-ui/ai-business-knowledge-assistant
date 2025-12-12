import React from "react";
import { Card } from "../ui";

export interface UsageWidgetProps {
  label: string;
  used: number;
  total: number;
  unit?: string;
}

const UsageWidget: React.FC<UsageWidgetProps> = ({
  label,
  used,
  total,
  unit = "",
}) => {
  const percentage = Math.round((used / total) * 100);
  const isNearLimit = percentage >= 80;

  return (
    <Card variant="default" padding="md">
      <div className="flex items-center justify-between mb-3">
        <h4 className="text-text-main font-semibold text-sm">{label}</h4>
        <span
          className={`text-xs font-medium ${
            isNearLimit
              ? "text-warning dark:text-warning-dark"
              : "text-text-secondary"
          }`}
        >
          {percentage}%
        </span>
      </div>
      <div className="w-full bg-border-light dark:bg-border-dark rounded-full h-2 mb-2">
        <div
          className={`h-2 rounded-full transition-all duration-300 ${
            isNearLimit
              ? "bg-warning dark:bg-warning-dark"
              : "bg-primary"
          }`}
          style={{ width: `${percentage}%` }}
        />
      </div>
      <p className="text-text-secondary text-xs">
        {used.toLocaleString()} / {total.toLocaleString()} {unit}
      </p>
    </Card>
  );
};

export default UsageWidget;
