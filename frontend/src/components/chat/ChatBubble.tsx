import React, { useState } from "react";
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
  onRegenerate?: () => void;
  onFeedback?: (feedbackType: "positive" | "negative") => void;
}

const ChatBubble: React.FC<ChatBubbleProps> = ({
  message,
  onRegenerate,
  onFeedback,
}) => {
  const isUser = message.role === "user";
  const [copied, setCopied] = useState(false);

  const formatTime = (date: Date): string => {
    return new Intl.DateTimeFormat("en-US", {
      hour: "2-digit",
      minute: "2-digit",
    }).format(date);
  };

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(message.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (error) {
      console.error("Failed to copy:", error);
    }
  };

  const handleFeedback = (feedbackType: "positive" | "negative") => {
    if (onFeedback) {
      onFeedback(feedbackType);
    }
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
      <div className="flex-1 max-w-[70%]">
        <div className="bg-surface-light dark:bg-surface-dark border border-border-light dark:border-border-dark rounded-2xl rounded-tl-sm px-5 py-4">
          <p className="text-base leading-relaxed text-text-main whitespace-pre-wrap mb-4">
            {message.content}
          </p>

          {/* Source Files */}
          {message.sources && message.sources.length > 0 && (
            <div className="flex flex-wrap gap-2 pt-3 border-t border-border-light dark:border-border-dark">
              {message.sources.map((source, index) => (
                <button
                  key={index}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-background-light dark:bg-background-dark border border-border-light dark:border-border-dark hover:border-primary/50 transition-colors text-xs"
                >
                  <span className="material-symbols-outlined text-[16px] text-text-secondary">
                    description
                  </span>
                  <span className="text-text-main font-medium">
                    {source.doc_name}
                  </span>
                </button>
              ))}
            </div>
          )}

          {/* Action Buttons */}
          <div className="flex items-center gap-2 mt-4 pt-3 border-t border-border-light dark:border-border-dark">
            <button
              onClick={handleCopy}
              aria-label={copied ? "Text copied to clipboard" : "Copy response to clipboard"}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg hover:bg-background-light dark:hover:bg-background-dark transition-colors text-xs text-text-secondary hover:text-text-main"
            >
              <span className="material-symbols-outlined text-[16px]" aria-hidden="true">
                {copied ? "check" : "content_copy"}
              </span>
              <span>{copied ? "Copied!" : "Copy"}</span>
            </button>

            {onRegenerate && (
              <button
                onClick={onRegenerate}
                aria-label="Regenerate response"
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg hover:bg-background-light dark:hover:bg-background-dark transition-colors text-xs text-text-secondary hover:text-text-main"
              >
                <span className="material-symbols-outlined text-[16px]" aria-hidden="true">
                  refresh
                </span>
                <span>Regenerate</span>
              </button>
            )}

            <div className="flex-1"></div>

            <button
              onClick={() => handleFeedback("positive")}
              className="p-1.5 rounded-lg hover:bg-background-light dark:hover:bg-background-dark transition-colors text-text-secondary hover:text-text-main"
              aria-label="Good response"
            >
              <span className="material-symbols-outlined text-[18px]" aria-hidden="true">
                thumb_up
              </span>
            </button>

            <button
              onClick={() => handleFeedback("negative")}
              className="p-1.5 rounded-lg hover:bg-background-light dark:hover:bg-background-dark transition-colors text-text-secondary hover:text-text-main"
              aria-label="Bad response"
            >
              <span className="material-symbols-outlined text-[18px]" aria-hidden="true">
                thumb_down
              </span>
            </button>
          </div>
        </div>

        <p className="text-xs text-text-secondary mt-2">
          {formatTime(message.timestamp)}
        </p>
      </div>
    </div>
  );
};

export default ChatBubble;
