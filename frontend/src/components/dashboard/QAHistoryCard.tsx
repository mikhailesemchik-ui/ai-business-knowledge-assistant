import React from "react";
import { Card } from "../ui";

export interface QAHistoryItem {
  id: string;
  question: string;
  preview: string;
  timestamp: string;
  source?: string;
}

export interface QAHistoryCardProps {
  item: QAHistoryItem;
  onClick?: () => void;
}

const QAHistoryCard: React.FC<QAHistoryCardProps> = ({ item, onClick }) => {
  return (
    <div
      onClick={onClick}
      className="bg-surface-light dark:bg-surface-dark rounded-2xl border border-transparent hover:border-primary/50 shadow-sm hover:shadow-md cursor-pointer transition-all duration-200 p-5"
    >
      <div className="flex items-start justify-between gap-4 mb-2">
        <h4 className="text-text-main font-semibold text-base hover:text-black/80 dark:hover:text-white/80 line-clamp-1 flex-1">
          {item.question}
        </h4>
        <span className="text-xs text-text-secondary shrink-0">
          {item.timestamp}
        </span>
      </div>
      <p className="text-text-secondary text-sm line-clamp-2 mb-3">
        {item.preview}
      </p>
      {item.source && (
        <div className="flex items-center gap-1.5 text-xs text-text-secondary">
          <span className="material-symbols-outlined text-[16px] text-primary">
            description
          </span>
          <span className="truncate">Source: {item.source}</span>
        </div>
      )}
    </div>
  );
};

export default QAHistoryCard;
