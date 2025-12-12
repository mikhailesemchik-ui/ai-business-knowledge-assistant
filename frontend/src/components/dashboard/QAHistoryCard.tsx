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
    <Card
      variant="clickable"
      padding="md"
      onClick={onClick}
      className="group"
    >
      <div className="flex items-start justify-between mb-2">
        <h4 className="text-text-main font-semibold text-base group-hover:text-black/80 dark:group-hover:text-white/80 line-clamp-2">
          {item.question}
        </h4>
        <span className="material-symbols-outlined text-text-secondary group-hover:text-text-main text-[20px]">
          arrow_forward
        </span>
      </div>
      <p className="text-text-secondary text-sm line-clamp-2 mb-3">
        {item.preview}
      </p>
      <div className="flex items-center gap-2 text-xs text-text-secondary">
        <span className="material-symbols-outlined text-[16px]">schedule</span>
        <span>{item.timestamp}</span>
        {item.source && (
          <>
            <span>•</span>
            <span className="material-symbols-outlined text-[16px]">
              description
            </span>
            <span className="truncate">{item.source}</span>
          </>
        )}
      </div>
    </Card>
  );
};

export default QAHistoryCard;
