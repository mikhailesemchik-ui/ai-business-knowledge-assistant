import React, { useEffect, useRef } from "react";

export interface ChatInputProps {
  value: string;
  onChange: (value: string) => void;
  onSubmit: () => void;
  disabled?: boolean;
  placeholder?: string;
  maxAutoHeight?: number;
  minAutoHeight?: number;
}

const ChatInput: React.FC<ChatInputProps> = ({
  value,
  onChange,
  onSubmit,
  disabled = false,
  placeholder = "Ask a question about your documents...",
  maxAutoHeight = 240,
  minAutoHeight = 48,
}) => {
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Auto-resize textarea with min/max height limits
  useEffect(() => {
    const textarea = textareaRef.current;
    if (textarea) {
      // Reset height to auto to get correct scrollHeight
      textarea.style.height = "auto";

      // Get the natural scroll height
      const scrollHeight = textarea.scrollHeight;

      // Clamp height between min and max
      const clampedHeight = Math.max(minAutoHeight, Math.min(scrollHeight, maxAutoHeight));
      textarea.style.height = `${clampedHeight}px`;

      // Show scrollbar only if content exceeds max height
      textarea.style.overflowY = scrollHeight > maxAutoHeight ? "auto" : "hidden";
    }
  }, [value, maxAutoHeight, minAutoHeight]);

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      if (value.trim() && !disabled) {
        onSubmit();
      }
    }
  };

  return (
    <div className="bg-surface-light dark:bg-surface-dark border-t border-border-light dark:border-border-dark p-4">
      <div className="max-w-4xl mx-auto">
        <div className="flex gap-3 items-end">
          <div className="flex-1 relative">
            <textarea
              ref={textareaRef}
              value={value}
              onChange={(e) => onChange(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={placeholder}
              disabled={disabled}
              rows={1}
              style={{ scrollbarGutter: "stable" }}
              className="w-full px-4 py-3 pr-[80px] rounded-2xl border border-border-light dark:border-border-dark bg-background-light dark:bg-background-dark text-text-main placeholder:text-text-secondary focus:outline-none focus:ring-2 focus:ring-primary resize-none no-scroll-arrows"
            />
            <button
              onClick={onSubmit}
              disabled={!value.trim() || disabled}
              className="absolute right-3 bottom-3 size-10 rounded-full bg-primary hover:bg-primary-hover disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center transition-all"
            >
              <span className="material-symbols-outlined text-black text-xl">
                send
              </span>
            </button>
          </div>
        </div>
        <p className="text-xs text-text-secondary mt-2 text-center">
          Press Enter to send, Shift+Enter for new line
        </p>
      </div>
    </div>
  );
};

export default ChatInput;
