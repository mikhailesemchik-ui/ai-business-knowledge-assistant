import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "../test/test-utils";
import ChatBubble from "../components/chat/ChatBubble";
import type { ChatMessage } from "../components/chat/ChatBubble";

// Mock navigator.clipboard
Object.assign(navigator, {
  clipboard: {
    writeText: vi.fn().mockResolvedValue(undefined),
  },
});

describe("ChatBubble", () => {
  const baseUserMessage: ChatMessage = {
    id: "1",
    role: "user",
    content: "Hello, this is a user message",
    timestamp: new Date("2024-01-15T10:30:00"),
  };

  const baseAssistantMessage: ChatMessage = {
    id: "2",
    role: "assistant",
    content: "Hello! I am the AI assistant.",
    timestamp: new Date("2024-01-15T10:31:00"),
  };

  describe("User Message Rendering", () => {
    it("renders user message correctly", () => {
      render(<ChatBubble message={baseUserMessage} />);

      expect(screen.getByText("Hello, this is a user message")).toBeInTheDocument();
    });

    it("displays user icon for user messages", () => {
      render(<ChatBubble message={baseUserMessage} />);

      expect(screen.getByText("person")).toBeInTheDocument();
    });

    it("displays timestamp for user messages", () => {
      render(<ChatBubble message={baseUserMessage} />);

      // Check for time format (10:30 AM)
      expect(screen.getByText(/10:30/)).toBeInTheDocument();
    });
  });

  describe("Assistant Message Rendering", () => {
    it("renders assistant message correctly", () => {
      render(<ChatBubble message={baseAssistantMessage} />);

      expect(screen.getByText("Hello! I am the AI assistant.")).toBeInTheDocument();
    });

    it("displays AI icon for assistant messages", () => {
      render(<ChatBubble message={baseAssistantMessage} />);

      expect(screen.getByText("psychology")).toBeInTheDocument();
    });

    it("displays feedback buttons for assistant messages", () => {
      render(<ChatBubble message={baseAssistantMessage} />);

      expect(screen.getByText("thumb_up")).toBeInTheDocument();
      expect(screen.getByText("thumb_down")).toBeInTheDocument();
    });

    it("displays copy button for assistant messages", () => {
      render(<ChatBubble message={baseAssistantMessage} />);

      expect(screen.getByText("Copy")).toBeInTheDocument();
    });
  });

  describe("Sources", () => {
    it("renders source references when provided", () => {
      const messageWithSources: ChatMessage = {
        ...baseAssistantMessage,
        sources: [
          {
            doc_id: "doc-1",
            doc_name: "Company Policy.pdf",
            chunk_text: "Some relevant text",
            relevance_score: 0.95,
          },
          {
            doc_id: "doc-2",
            doc_name: "Employee Handbook.docx",
            chunk_text: "More relevant text",
            relevance_score: 0.85,
          },
        ],
      };

      render(<ChatBubble message={messageWithSources} />);

      expect(screen.getByText("Company Policy.pdf")).toBeInTheDocument();
      expect(screen.getByText("Employee Handbook.docx")).toBeInTheDocument();
    });

    it("does not render sources section when no sources provided", () => {
      render(<ChatBubble message={baseAssistantMessage} />);

      expect(screen.queryByText("description")).not.toBeInTheDocument();
    });
  });

  describe("Interactions", () => {
    it("copies message content when copy button is clicked", async () => {
      render(<ChatBubble message={baseAssistantMessage} />);

      const copyButton = screen.getByText("Copy").closest("button");
      expect(copyButton).toBeInTheDocument();

      fireEvent.click(copyButton!);

      expect(navigator.clipboard.writeText).toHaveBeenCalledWith(
        "Hello! I am the AI assistant."
      );
    });

    it("shows regenerate button when onRegenerate is provided", () => {
      const onRegenerate = vi.fn();
      render(
        <ChatBubble message={baseAssistantMessage} onRegenerate={onRegenerate} />
      );

      expect(screen.getByText("Regenerate")).toBeInTheDocument();
    });

    it("calls onRegenerate when regenerate button is clicked", () => {
      const onRegenerate = vi.fn();
      render(
        <ChatBubble message={baseAssistantMessage} onRegenerate={onRegenerate} />
      );

      const regenerateButton = screen.getByText("Regenerate").closest("button");
      fireEvent.click(regenerateButton!);

      expect(onRegenerate).toHaveBeenCalled();
    });

    it("does not show regenerate button when onRegenerate is not provided", () => {
      render(<ChatBubble message={baseAssistantMessage} />);

      expect(screen.queryByText("Regenerate")).not.toBeInTheDocument();
    });
  });

  describe("Content Formatting", () => {
    it("preserves whitespace in message content", () => {
      const messageWithWhitespace: ChatMessage = {
        ...baseAssistantMessage,
        content: "Line 1\nLine 2\n\nLine 4",
      };

      render(<ChatBubble message={messageWithWhitespace} />);

      // The content should be rendered with whitespace preserved
      const contentElement = screen.getByText(/Line 1/);
      expect(contentElement).toHaveClass("whitespace-pre-wrap");
    });
  });
});
