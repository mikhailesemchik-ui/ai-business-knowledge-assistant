import React from "react";
import type { SourceReference } from "../../types/document";

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: SourceReference[];
  timestamp: Date;
}

export interface ChatBubbleProps {
  message: ChatMessage;
}

const ChatBubble: React.FC<ChatBubbleProps> = ({ message }) => {
  const isUser = message.role === "user";

  const formatTime = (date: Date): string => {
    return new Intl.DateTimeFormat("en-US", {
      hour: "2-digit",
      minute: "2-digit",
    }).format(date);
  };

  if (isUser) {
    return (
      <div className="flex justify-end gap-3 mb-6">
        <div className="max-w-[70%]">
          <div className="bg-primary text-black rounded-2xl rounded-tr-sm px-5 py-3">
            <p className="text-base leading-relaxed whitespace-pre-wrap">
              {message.content}
            </p>
          </div>
          <p className="text-xs text-text-secondary mt-1 text-right">
            {formatTime(message.timestamp)}
          </p>
        </div>
        <div className="size-10 rounded-full bg-primary flex items-center justify-center shrink-0">
          <span className="material-symbols-outlined text-black text-xl">
            person
          </span>
        </div>
      </div>
    );
  }

  return (
    <div className="flex gap-3 mb-6">
      <div className="size-10 rounded-full bg-primary/20 flex items-center justify-center shrink-0">
        <span className="material-symbols-outlined text-text-main text-xl">
          psychology
        </span>
      </div>
      <div className="max-w-[70%]">
        <div className="bg-surface-light dark:bg-surface-dark border border-border-light dark:border-border-dark rounded-2xl rounded-tl-sm px-5 py-3">
          <p className="text-base leading-relaxed text-text-main whitespace-pre-wrap">
            {message.content}
          </p>
        </div>

        {/* Sources */}
        {message.sources && message.sources.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-2">
            {message.sources.map((source, index) => (
              <button
                key={index}
                className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-background-light dark:bg-background-dark border border-border-light dark:border-border-dark hover:border-primary/50 transition-colors text-xs"
              >
                <span className="material-symbols-outlined text-[14px] text-text-secondary">
                  description
                </span>
                <span className="text-text-main font-medium">
                  {source.doc_name}
                </span>
                {source.relevance_score && (
                  <span className="text-text-secondary">
                    {Math.round(source.relevance_score * 100)}%
                  </span>
                )}
              </button>
            ))}
          </div>
        )}

        <p className="text-xs text-text-secondary mt-2">
          {formatTime(message.timestamp)}
        </p>
      </div>
    </div>
  );
};

export default ChatBubble;
