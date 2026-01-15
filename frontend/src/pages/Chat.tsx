import React, { useState, useRef, useEffect } from "react";
import { ChatBubble, ChatInput } from "../components/chat";
import DocumentSelector from "../components/chat/DocumentSelector";
import type { ChatMessage } from "../components/chat";
import {
  useAskQuestion,
  useDocuments,
  useCreateSession,
  useChatSession,
  useAddMessage,
} from "../hooks";

const Chat: React.FC = () => {
  const [inputValue, setInputValue] = useState("");
  const [selectedDocIds, setSelectedDocIds] = useState<string[]>([]);
  const [showDocSelector, setShowDocSelector] = useState(false);
  const [currentSessionId, setCurrentSessionId] = useState<string | null>(() => {
    // Load session ID from localStorage
    return localStorage.getItem("current_chat_session");
  });
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const hasLoadedSelectionRef = useRef<string | null>(null);

  const askMutation = useAskQuestion();
  const createSessionMutation = useCreateSession();
  const addMessageMutation = useAddMessage();
  const { data: documents } = useDocuments({ skip: 0, limit: 100 });
  const { data: sessionData, isLoading: sessionLoading } = useChatSession(currentSessionId);

  // Convert backend messages to frontend format
  const messages: ChatMessage[] = sessionData?.messages.map((msg) => ({
    id: msg.message_id,
    role: msg.role as "user" | "assistant",
    content: msg.content,
    sources: msg.sources,
    timestamp: new Date(msg.timestamp),
  })) || [];

  // Load saved document selection for current session (only once per session)
  useEffect(() => {
    if (currentSessionId && documents && hasLoadedSelectionRef.current !== currentSessionId) {
      hasLoadedSelectionRef.current = currentSessionId;
      const storageKey = `chat_session_${currentSessionId}_docs`;
      const savedSelection = localStorage.getItem(storageKey);

      console.log('[Document Selection] Loading:', {
        sessionId: currentSessionId,
        savedSelection,
        documentsCount: documents.length
      });

      if (savedSelection) {
        try {
          const docIds = JSON.parse(savedSelection);
          // Filter out any documents that no longer exist
          const validDocIds = docIds.filter((id: string) =>
            documents?.some((d) => d.doc_id === id && d.is_indexed)
          );
          console.log('[Document Selection] Loaded valid docs:', validDocIds);
          setSelectedDocIds(validDocIds);
        } catch (error) {
          console.error("Failed to load document selection:", error);
          setSelectedDocIds([]);
        }
      } else {
        // New session - start with no documents selected
        console.log('[Document Selection] No saved selection, starting empty');
        setSelectedDocIds([]);
      }
    }
  }, [currentSessionId, documents]);

  // Save document selection whenever it changes (only after initial load)
  useEffect(() => {
    // Only save if we've already loaded the selection for this session
    if (currentSessionId && hasLoadedSelectionRef.current === currentSessionId) {
      const storageKey = `chat_session_${currentSessionId}_docs`;
      localStorage.setItem(storageKey, JSON.stringify(selectedDocIds));
      console.log('[Document Selection] Saved:', {
        sessionId: currentSessionId,
        selectedDocIds,
        storageKey
      });
    }
  }, [currentSessionId, selectedDocIds]);

  // Create session if none exists
  useEffect(() => {
    const createSessionIfNeeded = async () => {
      if (!currentSessionId && !createSessionMutation.isPending) {
        try {
          const session = await createSessionMutation.mutateAsync();
          setCurrentSessionId(session.session_id);
          localStorage.setItem("current_chat_session", session.session_id);
        } catch (error) {
          console.error("Failed to create session:", error);
        }
      }
    };
    createSessionIfNeeded();
  }, [currentSessionId, createSessionMutation]);

  // Auto-scroll to bottom when new messages are added
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleNewChat = async () => {
    try {
      const session = await createSessionMutation.mutateAsync();
      setCurrentSessionId(session.session_id);
      localStorage.setItem("current_chat_session", session.session_id);
      // Reset the loaded flag so the new session can load its selection
      hasLoadedSelectionRef.current = null;
      // New chat starts with no documents selected
      setSelectedDocIds([]);
    } catch (error) {
      alert(`Failed to create new chat: ${(error as Error).message}`);
    }
  };

  const handleSendMessage = async () => {
    if (!inputValue.trim() || askMutation.isPending || !currentSessionId) return;

    const question = inputValue.trim();
    setInputValue("");

    try {
      // Save user message to backend
      await addMessageMutation.mutateAsync({
        sessionId: currentSessionId,
        message: {
          role: "user",
          content: question,
        },
      });

      // Get temperature from localStorage (set in Settings)
      const temperature = parseFloat(
        localStorage.getItem("qa_temperature") || "0.0"
      );

      // Call Q&A API
      const response = await askMutation.mutateAsync({
        question,
        doc_ids: selectedDocIds.length > 0 ? selectedDocIds : undefined,
        top_k: 5,
        temperature,
      });

      // Save AI response to backend
      await addMessageMutation.mutateAsync({
        sessionId: currentSessionId,
        message: {
          role: "assistant",
          content: response.answer,
          sources: response.sources,
        },
      });
    } catch (error) {
      // Save error message to backend
      try {
        await addMessageMutation.mutateAsync({
          sessionId: currentSessionId,
          message: {
            role: "assistant",
            content: `Sorry, I encountered an error: ${
              (error as Error).message || "Unknown error"
            }. Please try again.`,
          },
        });
      } catch (saveError) {
        console.error("Failed to save error message:", saveError);
      }
    }
  };

  const indexedCount = documents?.filter((d) => d.is_indexed).length || 0;

  if (sessionLoading || (!currentSessionId && createSessionMutation.isPending)) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center">
          <span className="material-symbols-outlined text-6xl text-primary animate-spin">
            progress_activity
          </span>
          <p className="mt-4 text-text-secondary">Loading chat...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-[calc(100vh-2rem)] gap-6">
      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <header className="shrink-0">
          <div className="flex items-start justify-between gap-6 pb-4">
            <div>
              <h1 className="text-4xl font-bold text-text-main tracking-tight">
                Q&A Chat
              </h1>
              <p className="text-text-secondary text-base">
                Ask questions about your documents
              </p>
            </div>
            <div className="flex items-center gap-2 shrink-0 ml-auto">
              <button
                onClick={handleNewChat}
                disabled={createSessionMutation.isPending}
                aria-label="Start a new chat session"
                className="px-4 py-2 rounded-full bg-primary hover:bg-primary-hover text-black font-medium transition-colors flex items-center gap-2 disabled:opacity-50"
              >
                <span className="material-symbols-outlined text-lg" aria-hidden="true">add</span>
                New Chat
              </button>
              <button
                onClick={() => setShowDocSelector(!showDocSelector)}
                aria-label={showDocSelector ? "Hide document selector" : "Show document selector"}
                aria-expanded={showDocSelector}
                className="px-4 py-2 rounded-full border border-border-light dark:border-border-dark hover:border-primary text-text-main transition-colors text-sm font-medium flex items-center gap-2"
              >
                <span className="material-symbols-outlined text-lg" aria-hidden="true">
                  {showDocSelector ? "visibility_off" : "tune"}
                </span>
                Documents ({selectedDocIds.length}/{indexedCount})
              </button>
            </div>
          </div>
          <div className="border-b border-border-light dark:border-border-dark mb-6"></div>
        </header>

        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto mb-6" role="log" aria-live="polite" aria-label="Chat messages">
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
                {(askMutation.isPending || addMessageMutation.isPending) && (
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
            disabled={
              askMutation.isPending ||
              addMessageMutation.isPending ||
              selectedDocIds.length === 0 ||
              !currentSessionId
            }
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
