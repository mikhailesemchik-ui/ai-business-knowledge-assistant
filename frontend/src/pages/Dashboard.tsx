import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Button, Input } from "../components/ui";
import {
  StatsCard,
  QAHistoryCard,
  UsageWidget,
} from "../components/dashboard";
import type { QAHistoryItem } from "../components/dashboard";
import { useDocuments, useHealth, useChatSessions } from "../hooks";
import { chatAPI } from "../api/chat";
import type { ChatSessionWithMessages } from "../api/chat";

const Dashboard: React.FC = () => {
  const navigate = useNavigate();

  // Fetch real data from API
  const { data: documents, isLoading: docsLoading, error: docsError } = useDocuments({
    skip: 0,
    limit: 100,
  });
  const { data: health, isLoading: healthLoading } = useHealth();
  const { data: sessions } = useChatSessions();

  // State for recent Q&A history
  const [recentQA, setRecentQA] = useState<QAHistoryItem[]>([]);

  // Format file size with appropriate unit
  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return "0 B";
    const k = 1024;
    const sizes = ["B", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${parseFloat((bytes / Math.pow(k, i)).toFixed(2))} ${sizes[i]}`;
  };

  // Calculate stats from real data
  const totalDocs = documents?.length || 0;
  const indexedDocs = documents?.filter((d) => d.is_indexed).length || 0;
  const totalSize = documents?.reduce((acc, d) => acc + d.file_size, 0) || 0;
  const sizeInMB = totalSize / (1024 * 1024);

  // Stats with real data
  const stats = [
    {
      icon: "description",
      label: "Total Documents",
      value: totalDocs,
      iconBgColor: "bg-blue-50",
      iconColor: "text-blue-500",
    },
    {
      icon: "check_circle",
      label: "Indexed Documents",
      value: indexedDocs,
      iconBgColor: "bg-green-50",
      iconColor: "text-green-500",
    },
    {
      icon: "storage",
      label: "Storage Used",
      value: formatFileSize(totalSize),
      iconBgColor: "bg-orange-50",
      iconColor: "text-orange-500",
    },
    {
      icon: "cloud",
      label: "API Status",
      value: health?.status === "healthy" ? "Healthy" : "Checking...",
      iconBgColor: health?.status === "healthy" ? "bg-green-50" : "bg-yellow-50",
      iconColor: health?.status === "healthy" ? "text-green-500" : "text-yellow-500",
    },
  ];

  // Fetch and transform recent Q&A history
  useEffect(() => {
    const fetchRecentQA = async () => {
      if (!sessions || sessions.length === 0) {
        setRecentQA([]);
        return;
      }

      try {
        // Get the 3 most recent sessions
        const recentSessions = sessions.slice(0, 3);
        const qaItems: QAHistoryItem[] = [];

        for (const session of recentSessions) {
          try {
            const sessionWithMessages = await chatAPI.getSession(session.session_id);
            const messages = sessionWithMessages.messages;

            // Find the most recent user+assistant pair
            for (let i = messages.length - 1; i >= 0; i--) {
              const msg = messages[i];
              if (msg.role === "assistant") {
                // Find the preceding user message
                const userMsg = messages[i - 1];
                if (userMsg && userMsg.role === "user") {
                  // Format timestamp
                  const timestamp = new Date(msg.timestamp);
                  const now = new Date();
                  const diffMs = now.getTime() - timestamp.getTime();
                  const diffMins = Math.floor(diffMs / 60000);
                  const diffHours = Math.floor(diffMs / 3600000);
                  const diffDays = Math.floor(diffMs / 86400000);

                  let timeAgo: string;
                  if (diffMins < 1) timeAgo = "Just now";
                  else if (diffMins < 60) timeAgo = `${diffMins}m ago`;
                  else if (diffHours < 24) timeAgo = `${diffHours}h ago`;
                  else timeAgo = `${diffDays}d ago`;

                  // Get source from first source reference
                  const source = msg.sources?.[0]?.doc_name;

                  qaItems.push({
                    id: msg.message_id,
                    question: userMsg.content,
                    preview: msg.content,
                    timestamp: timeAgo,
                    source,
                  });
                  break; // Only get the most recent Q&A from this session
                }
              }
            }
          } catch (error) {
            console.error(`Failed to fetch session ${session.session_id}:`, error);
          }
        }

        setRecentQA(qaItems);
      } catch (error) {
        console.error("Failed to fetch recent Q&A:", error);
        setRecentQA([]);
      }
    };

    fetchRecentQA();
  }, [sessions]);

  // Loading state
  if (docsLoading || healthLoading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <span className="material-symbols-outlined text-6xl text-primary animate-spin">
            progress_activity
          </span>
          <p className="mt-4 text-text-secondary">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  // Error state
  if (docsError) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center max-w-md">
          <span className="material-symbols-outlined text-6xl text-error mb-4">
            error
          </span>
          <h2 className="text-2xl font-bold text-text-main mb-2">
            Unable to Load Dashboard
          </h2>
          <p className="text-text-secondary mb-6">
            {(docsError as Error).message || "Failed to connect to the API"}
          </p>
          <Button
            variant="primary"
            onClick={() => window.location.reload()}
          >
            Retry
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-8">
      {/* Page Header */}
      <header className="flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div>
          <h1 className="text-4xl font-bold text-text-main tracking-tight">
            Dashboard
          </h1>
          <p className="text-text-secondary text-base mt-2">
            Your knowledge hub overview
          </p>
        </div>
        <Button
          variant="primary"
          icon="add"
          onClick={() => navigate("/upload")}
        >
          Upload Document
        </Button>
      </header>

      {/* Quick Search */}
      <div className="w-full">
        <div className="relative">
          <Input
            type="text"
            placeholder="Quick search across all documents..."
            icon="search"
            className="h-14 text-base"
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                navigate("/knowledge");
              }
            }}
          />
          <div className="absolute inset-y-0 right-2 flex items-center">
            <button
              onClick={() => navigate("/knowledge")}
              className="p-2 rounded-full hover:bg-background-light dark:hover:bg-surface-dark text-text-secondary hover:text-text-main transition-colors"
            >
              <span className="material-symbols-outlined text-[20px]">
                tune
              </span>
            </button>
          </div>
        </div>
      </div>

      {/* Stats Grid */}
      <section>
        <h2 className="text-xl font-bold text-text-main mb-4">
          Quick Overview
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {stats.map((stat, index) => (
            <StatsCard key={index} {...stat} />
          ))}
        </div>
      </section>

      {/* Recent Q&A and Usage */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent Q&A Section */}
        <section className="lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-bold text-text-main">
              Recent Q&A History
            </h2>
            <button
              onClick={() => navigate("/chat")}
              className="text-text-secondary hover:text-text-main text-sm font-medium flex items-center gap-1 transition-colors"
            >
              View All
              <span className="material-symbols-outlined text-[16px]">
                arrow_forward
              </span>
            </button>
          </div>
          {recentQA.length > 0 ? (
            <div className="flex flex-col gap-4">
              {recentQA.map((item) => (
                <QAHistoryCard
                  key={item.id}
                  item={item}
                  onClick={() => navigate("/chat")}
                />
              ))}
            </div>
          ) : (
            <div className="bg-surface-light dark:bg-surface-dark p-8 rounded-2xl text-center border border-border-light dark:border-border-dark">
              <span className="material-symbols-outlined text-6xl text-text-secondary mb-4">
                chat
              </span>
              <p className="text-text-secondary mb-4">
                No questions asked yet. Start by asking a question!
              </p>
              <Button
                variant="primary"
                size="sm"
                onClick={() => navigate("/chat")}
              >
                Ask a Question
              </Button>
            </div>
          )}
        </section>

        {/* Usage Section */}
        <section>
          <h2 className="text-xl font-bold text-text-main mb-4">Usage</h2>
          <div className="flex flex-col gap-4">
            <UsageWidget
              label="Document Storage"
              used={parseFloat(sizeInMB)}
              total={1000}
              unit="MB"
            />
            <UsageWidget
              label="Documents Indexed"
              used={indexedDocs}
              total={totalDocs || 1}
              unit="docs"
            />
            <UsageWidget
              label="API Health"
              used={health?.status === "healthy" ? 100 : 0}
              total={100}
              unit="%"
            />
          </div>
        </section>
      </div>

      {/* Quick Actions */}
      <section className="pb-10">
        <h2 className="text-xl font-bold text-text-main mb-4">
          Quick Actions
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <button
            onClick={() => navigate("/upload")}
            className="flex items-center gap-4 p-5 rounded-2xl bg-surface-light dark:bg-surface-dark border border-transparent hover:border-primary/50 shadow-sm hover:shadow-md transition-all text-left group"
          >
            <div className="size-12 rounded-full bg-primary/20 flex items-center justify-center">
              <span className="material-symbols-outlined text-text-main">
                upload_file
              </span>
            </div>
            <div>
              <h3 className="text-text-main font-semibold text-base group-hover:text-black/80 dark:group-hover:text-white/80">
                Upload Document
              </h3>
              <p className="text-text-secondary text-sm">
                Add new files to knowledge base
              </p>
            </div>
          </button>

          <button
            onClick={() => navigate("/chat")}
            className="flex items-center gap-4 p-5 rounded-2xl bg-surface-light dark:bg-surface-dark border border-transparent hover:border-primary/50 shadow-sm hover:shadow-md transition-all text-left group"
          >
            <div className="size-12 rounded-full bg-primary/20 flex items-center justify-center">
              <span className="material-symbols-outlined text-text-main">
                chat
              </span>
            </div>
            <div>
              <h3 className="text-text-main font-semibold text-base group-hover:text-black/80 dark:group-hover:text-white/80">
                Ask a Question
              </h3>
              <p className="text-text-secondary text-sm">
                Get instant answers from AI
              </p>
            </div>
          </button>

          <button
            onClick={() => navigate("/knowledge")}
            className="flex items-center gap-4 p-5 rounded-2xl bg-surface-light dark:bg-surface-dark border border-transparent hover:border-primary/50 shadow-sm hover:shadow-md transition-all text-left group"
          >
            <div className="size-12 rounded-full bg-primary/20 flex items-center justify-center">
              <span className="material-symbols-outlined text-text-main">
                search
              </span>
            </div>
            <div>
              <h3 className="text-text-main font-semibold text-base group-hover:text-black/80 dark:group-hover:text-white/80">
                Search Knowledge Base
              </h3>
              <p className="text-text-secondary text-sm">
                Browse all documents
              </p>
            </div>
          </button>
        </div>
      </section>
    </div>
  );
};

export default Dashboard;
