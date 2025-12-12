import React from "react";
import { Button, Input } from "../components/ui";
import {
  StatsCard,
  QAHistoryCard,
  UsageWidget,
} from "../components/dashboard";
import type { QAHistoryItem } from "../components/dashboard";

const Dashboard: React.FC = () => {
  // Mock data - will be replaced with API calls
  const stats = [
    {
      icon: "description",
      label: "Total Documents",
      value: 1247,
      change: 12,
      trend: "up" as const,
      iconBgColor: "bg-blue-50",
      iconColor: "text-blue-500",
    },
    {
      icon: "chat_bubble",
      label: "Questions Answered",
      value: 892,
      change: 8,
      trend: "up" as const,
      iconBgColor: "bg-green-50",
      iconColor: "text-green-500",
    },
    {
      icon: "people",
      label: "Active Users",
      value: 45,
      change: 5,
      trend: "down" as const,
      iconBgColor: "bg-purple-50",
      iconColor: "text-purple-500",
    },
    {
      icon: "storage",
      label: "Storage Used",
      value: "8.2 GB",
      iconBgColor: "bg-orange-50",
      iconColor: "text-orange-500",
    },
  ];

  const recentQA: QAHistoryItem[] = [
    {
      id: "1",
      question: "What is our remote work policy?",
      preview:
        "Employees can work remotely up to 3 days per week with manager approval...",
      timestamp: "2 hours ago",
      source: "HR_Policy_2024.pdf",
    },
    {
      id: "2",
      question: "How do I submit a travel reimbursement?",
      preview:
        "Use the expense management portal and upload all receipts within 30 days...",
      timestamp: "5 hours ago",
      source: "Finance_Guide.pdf",
    },
    {
      id: "3",
      question: "What are the Q4 revenue targets?",
      preview:
        "Q4 targets are set at $12.5M with a focus on enterprise clients...",
      timestamp: "Yesterday",
      source: "Q4_Strategy.pdf",
    },
  ];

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
        <Button variant="primary" icon="add">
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
          />
          <div className="absolute inset-y-0 right-2 flex items-center">
            <button className="p-2 rounded-full hover:bg-background-light dark:hover:bg-surface-dark text-text-secondary hover:text-text-main transition-colors">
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
              Recent Questions
            </h2>
            <a
              href="/chat"
              className="text-text-secondary hover:text-text-main text-sm font-medium flex items-center gap-1 transition-colors"
            >
              View all
              <span className="material-symbols-outlined text-[16px]">
                arrow_forward
              </span>
            </a>
          </div>
          <div className="flex flex-col gap-4">
            {recentQA.map((item) => (
              <QAHistoryCard
                key={item.id}
                item={item}
                onClick={() => console.log("Navigate to:", item.id)}
              />
            ))}
          </div>
        </section>

        {/* Usage Section */}
        <section>
          <h2 className="text-xl font-bold text-text-main mb-4">Usage</h2>
          <div className="flex flex-col gap-4">
            <UsageWidget
              label="Document Storage"
              used={8200}
              total={15000}
              unit="MB"
            />
            <UsageWidget
              label="API Calls (Monthly)"
              used={4500}
              total={10000}
              unit="calls"
            />
            <UsageWidget
              label="Vector Embeddings"
              used={125000}
              total={200000}
              unit="chunks"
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
          <button className="flex items-center gap-4 p-5 rounded-2xl bg-surface-light dark:bg-surface-dark border border-transparent hover:border-primary/50 shadow-sm hover:shadow-md transition-all text-left group">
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

          <button className="flex items-center gap-4 p-5 rounded-2xl bg-surface-light dark:bg-surface-dark border border-transparent hover:border-primary/50 shadow-sm hover:shadow-md transition-all text-left group">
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

          <button className="flex items-center gap-4 p-5 rounded-2xl bg-surface-light dark:bg-surface-dark border border-transparent hover:border-primary/50 shadow-sm hover:shadow-md transition-all text-left group">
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
