import React from "react";
import { Card } from "../ui";

export interface StatsCardProps {
  icon: string;
  label: string;
  value: string | number;
  change?: number;
  trend?: "up" | "down";
  iconBgColor?: string;
  iconColor?: string;
}

const StatsCard: React.FC<StatsCardProps> = ({
  icon,
  label,
  value,
  change,
  trend,
  iconBgColor = "bg-primary/20",
  iconColor = "text-text-main",
}) => {
  return (
    <Card variant="default" padding="md" className="group hover:shadow-md">
      <div className="flex items-start justify-between">
        <div
          className={`size-12 rounded-full ${iconBgColor} flex items-center justify-center`}
        >
          <span className={`material-symbols-outlined ${iconColor}`}>
            {icon}
          </span>
        </div>
        {change !== undefined && (
          <div
            className={`flex items-center gap-1 text-sm font-medium ${
              trend === "up"
                ? "text-success dark:text-success-dark"
                : "text-error dark:text-error-dark"
            }`}
          >
            <span className="material-symbols-outlined text-[16px]">
              {trend === "up" ? "trending_up" : "trending_down"}
            </span>
            <span>{Math.abs(change)}%</span>
          </div>
        )}
      </div>
      <div className="mt-4">
        <h3 className="text-3xl font-bold text-text-main">{value}</h3>
        <p className="text-sm text-text-secondary mt-1">{label}</p>
      </div>
    </Card>
  );
};

export default StatsCard;
