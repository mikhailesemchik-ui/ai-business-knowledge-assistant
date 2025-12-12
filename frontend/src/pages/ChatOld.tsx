import React, { useState, useRef, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { ChatBubble, ChatInput } from "../components/chat";
import DocumentSelector from "../components/chat/DocumentSelector";
import type { ChatMessage } from "../components/chat";
import { useAskQuestion, useDocuments } from "../hooks";

const Chat: React.FC = () => {
  const navigate = useNavigate();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputValue, setInputValue] = useState("");
  const [selectedDocIds, setSelectedDocIds] = useState<string[]>([]);
  const [showDocSelector, setShowDocSelector] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const askMutation = useAskQuestion();
  const { data: documents } = useDocuments({ skip: 0, limit: 100 });

  // Auto-select all indexed documents on mount
  useEffect(() => {
    if (documents) {
      const indexedIds = documents
        .filter((d) => d.is_indexed)
        .map((d) => d.doc_id);
      setSelectedDocIds(indexedIds);
    }
  }, [documents]);

  // Auto-scroll to bottom when new messages are added
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputValue.trim() || askMutation.isPending) return;

    const question = inputValue.trim();
    setInputValue("");

    // Add user message
    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: "user",
      content: question,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMessage]);

    try {
      // Get temperature from localStorage (set in Settings)
      const temperature = parseFloat(
        localStorage.getItem("qa_temperature") || "0.0"
      );

      // Debug logging
      console.log("[DEBUG] Sending question with:", {
        question,
        selectedDocIds,
        doc_ids: selectedDocIds.length > 0 ? selectedDocIds : undefined,
        top_k: 5,
        temperature,
      });

      // Call API with selected documents
      const response = await askMutation.mutateAsync({
        question,
        doc_ids: selectedDocIds.length > 0 ? selectedDocIds : undefined,
        top_k: 5,
        temperature,
      });

      // Add AI response
      const aiMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: response.answer,
        sources: response.sources,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, aiMessage]);
    } catch (error) {
      // Add error message
      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: `Sorry, I encountered an error: ${
          (error as Error).message || "Unknown error"
        }. Please try again.`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    }
  };

  const indexedCount = documents?.filter((d) => d.is_indexed).length || 0;

  return (
    <div className="flex h-[calc(100vh-2rem)] gap-6">
      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <header className="flex items-center justify-between gap-6 pb-6 shrink-0">
          <div className="flex items-center gap-2">
            <button
              onClick={() => navigate("/")}
              className="text-text-secondary hover:text-text-main transition-colors"
            >
              <span className="material-symbols-outlined">arrow_back</span>
            </button>
            <div>
              <h1 className="text-4xl font-bold text-text-main tracking-tight">
                Q&A Chat
              </h1>
              <p className="text-text-secondary text-base">
                Ask questions about your documents
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setShowDocSelector(!showDocSelector)}
              className="px-4 py-2 rounded-full border border-border-light dark:border-border-dark hover:border-primary text-text-main transition-colors text-sm font-medium flex items-center gap-2"
            >
              <span className="material-symbols-outlined text-lg">
                {showDocSelector ? "visibility_off" : "tune"}
              </span>
              Documents ({selectedDocIds.length}/{indexedCount})
            </button>
            <button
              onClick={() => setMessages([])}
              className="px-4 py-2 rounded-full border border-border-light dark:border-border-dark hover:border-text-main text-text-secondary hover:text-text-main transition-colors text-sm font-medium"
            >
              Clear Chat
            </button>
          </div>
        </header>

        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto mb-6">
          <div className="max-w-4xl mx-auto">
            {messages.length === 0 ? (
              <div className="flex flex-col items-center justify-center h-full text-center py-20">
                <div className="size-20 rounded-full bg-primary/20 flex items-center justify-center mb-6">
                  <span className="material-symbols-outlined text-text-main text-5xl">
                    chat_bubble
                  </span>
                </div>
                <h2 className="text-2xl font-bold text-text-main mb-2">
                  Start a Conversation
                </h2>
                <p className="text-text-secondary mb-8 max-w-md">
                  Ask any question about your uploaded documents. I'll search
                  through them and provide answers with source references.
                </p>

                {/* Example Questions */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 w-full max-w-2xl">
                  {[
                    "What is our company's remote work policy?",
                    "How do I submit a travel reimbursement?",
                    "What are the Q4 revenue targets?",
                    "Summarize the employee benefits",
                  ].map((question, index) => (
                    <button
                      key={index}
                      onClick={() => setInputValue(question)}
                      className="p-4 rounded-2xl bg-surface-light dark:bg-surface-dark border border-border-light dark:border-border-dark hover:border-primary/50 text-left transition-all group"
                    >
                      <div className="flex items-start gap-3">
                        <span className="material-symbols-outlined text-text-secondary group-hover:text-primary transition-colors text-xl">
                          lightbulb
                        </span>
                        <p className="text-sm text-text-main">{question}</p>
                      </div>
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              <>
                {messages.map((message) => (
                  <ChatBubble key={message.id} message={message} />
                ))}

                {/* Loading indicator */}
                {askMutation.isPending && (
                  <div className="flex gap-3 mb-6">
                    <div className="size-10 rounded-full bg-primary/20 flex items-center justify-center shrink-0">
                      <span className="material-symbols-outlined text-text-main text-xl animate-spin">
                        progress_activity
                      </span>
                    </div>
                    <div className="bg-surface-light dark:bg-surface-dark border border-border-light dark:border-border-dark rounded-2xl rounded-tl-sm px-5 py-3">
                      <p className="text-base text-text-secondary">
                        Searching {selectedDocIds.length} document(s) and
                        generating answer...
                      </p>
                    </div>
                  </div>
                )}

                <div ref={messagesEndRef} />
              </>
            )}
          </div>
        </div>

        {/* Input Area */}
        <div className="shrink-0">
          <ChatInput
            value={inputValue}
            onChange={setInputValue}
            onSubmit={handleSendMessage}
            disabled={askMutation.isPending || selectedDocIds.length === 0}
            placeholder={
              selectedDocIds.length === 0
                ? "Select documents first..."
                : "Ask a question about your documents..."
            }
          />
        </div>
      </div>

      {/* Document Selector Sidebar */}
      {showDocSelector && (
        <div className="w-80 shrink-0">
          <DocumentSelector
            documents={documents || []}
            selectedDocIds={selectedDocIds}
            onSelectionChange={setSelectedDocIds}
          />
        </div>
      )}
    </div>
  );
};

export default Chat;
