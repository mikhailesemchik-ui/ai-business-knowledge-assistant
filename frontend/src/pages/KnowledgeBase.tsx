import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useDocuments, useDeleteDocument } from "../hooks";
import type { DocumentListItem } from "../types/document";

const KnowledgeBase: React.FC = () => {
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState("");
  const [filterType, setFilterType] = useState<string>("all");
  const [filterStatus, setFilterStatus] = useState<string>("all");
  const [deletingDocId, setDeletingDocId] = useState<string | null>(null);
  const [reindexingDocId, setReindexingDocId] = useState<string | null>(null);

  const { data: documents, isLoading } = useDocuments({ skip: 0, limit: 1000 });
  const deleteMutation = useDeleteDocument();

  // Filter and search documents
  const filteredDocuments = documents?.filter((doc) => {
    // Search filter
    const matchesSearch = doc.filename
      .toLowerCase()
      .includes(searchQuery.toLowerCase());

    // Type filter
    const matchesType =
      filterType === "all" || doc.file_type === filterType;

    // Status filter
    const matchesStatus =
      filterStatus === "all" ||
      (filterStatus === "indexed" && doc.is_indexed) ||
      (filterStatus === "processing" && !doc.is_indexed);

    return matchesSearch && matchesType && matchesStatus;
  });

  const handleDelete = async (doc: DocumentListItem) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${doc.filename}"? This action cannot be undone.`
    );

    if (!confirmed) return;

    try {
      setDeletingDocId(doc.doc_id);
      await deleteMutation.mutateAsync(doc.doc_id);
    } catch (error) {
      alert(
        `Failed to delete ${doc.filename}: ${
          (error as Error).message || "Unknown error"
        }`
      );
    } finally {
      setDeletingDocId(null);
    }
  };

  const handleReindex = async (doc: DocumentListItem) => {
    try {
      setReindexingDocId(doc.doc_id);
      const response = await fetch(
        `http://localhost:8000/api/v1/docs/${doc.doc_id}/reindex`,
        { method: "POST" }
      );

      if (!response.ok) {
        throw new Error("Failed to reindex document");
      }

      const result = await response.json();
      alert(result.message || "Document reindexed successfully");
      window.location.reload();
    } catch (error) {
      alert(
        `Failed to reindex ${doc.filename}: ${
          (error as Error).message || "Unknown error"
        }`
      );
    } finally {
      setReindexingDocId(null);
    }
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return "0 B";
    const k = 1024;
    const sizes = ["B", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${parseFloat((bytes / Math.pow(k, i)).toFixed(2))} ${sizes[i]}`;
  };

  const formatDate = (dateString: string): string => {
    const date = new Date(dateString);
    return new Intl.DateTimeFormat("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    }).format(date);
  };

  const uniqueTypes = Array.from(
    new Set(documents?.map((d) => d.file_type) || [])
  ).sort();

  return (
    <div className="space-y-6">
      {/* Header */}
      <header className="flex items-center justify-between gap-6">
        <div className="flex items-center gap-2">
          <button
            onClick={() => navigate("/")}
            className="text-text-secondary hover:text-text-main transition-colors"
          >
            <span className="material-symbols-outlined">arrow_back</span>
          </button>
          <div>
            <h1 className="text-4xl font-bold text-text-main tracking-tight">
              Knowledge Base
            </h1>
            <p className="text-text-secondary text-base">
              Manage your document library
            </p>
          </div>
        </div>
        <button
          onClick={() => navigate("/upload")}
          className="px-6 py-3 rounded-full bg-primary hover:bg-primary-hover text-black font-semibold transition-colors flex items-center gap-2"
        >
          <span className="material-symbols-outlined">upload</span>
          Upload Documents
        </button>
      </header>

      {/* Search and Filters */}
      <div className="bg-surface-light dark:bg-surface-dark rounded-2xl border border-border-light dark:border-border-dark p-6">
        <div className="flex flex-col md:flex-row gap-4">
          {/* Search */}
          <div className="flex-1">
            <div className="relative">
              <span className="material-symbols-outlined absolute left-4 top-1/2 -translate-y-1/2 text-text-secondary">
                search
              </span>
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search documents..."
                className="w-full pl-12 pr-4 py-3 rounded-xl border border-border-light dark:border-border-dark bg-background-light dark:bg-background-dark text-text-main placeholder:text-text-secondary focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>
          </div>

          {/* File Type Filter */}
          <div className="w-full md:w-48">
            <select
              value={filterType}
              onChange={(e) => setFilterType(e.target.value)}
              className="w-full px-4 py-3 rounded-xl border border-border-light dark:border-border-dark bg-background-light dark:bg-background-dark text-text-main focus:outline-none focus:ring-2 focus:ring-primary"
            >
              <option value="all">All Types</option>
              {uniqueTypes.map((type) => (
                <option key={type} value={type}>
                  {type.toUpperCase()}
                </option>
              ))}
            </select>
          </div>

          {/* Status Filter */}
          <div className="w-full md:w-48">
            <select
              value={filterStatus}
              onChange={(e) => setFilterStatus(e.target.value)}
              className="w-full px-4 py-3 rounded-xl border border-border-light dark:border-border-dark bg-background-light dark:bg-background-dark text-text-main focus:outline-none focus:ring-2 focus:ring-primary"
            >
              <option value="all">All Status</option>
              <option value="indexed">Indexed</option>
              <option value="processing">Processing</option>
            </select>
          </div>
        </div>

        {/* Results count */}
        <div className="mt-4 text-sm text-text-secondary">
          Showing {filteredDocuments?.length || 0} of {documents?.length || 0}{" "}
          documents
        </div>
      </div>

      {/* Documents Grid */}
      {isLoading ? (
        <div className="bg-surface-light dark:bg-surface-dark rounded-2xl p-8 text-center">
          <span className="material-symbols-outlined text-6xl text-primary animate-spin">
            progress_activity
          </span>
          <p className="mt-4 text-text-secondary">Loading documents...</p>
        </div>
      ) : filteredDocuments?.length === 0 ? (
        <div className="bg-surface-light dark:bg-surface-dark rounded-2xl p-8 text-center border border-border-light dark:border-border-dark">
          <span className="material-symbols-outlined text-6xl text-text-secondary mb-4">
            folder_open
          </span>
          <p className="text-text-secondary">
            {searchQuery || filterType !== "all" || filterStatus !== "all"
              ? "No documents match your filters"
              : "No documents uploaded yet"}
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4">
          {filteredDocuments?.map((doc) => (
            <div
              key={doc.doc_id}
              className="bg-surface-light dark:bg-surface-dark rounded-2xl border border-border-light dark:border-border-dark hover:border-primary/50 transition-all p-6"
            >
              <div className="flex items-start gap-4">
                {/* Icon */}
                <div className="size-12 rounded-lg bg-primary/20 flex items-center justify-center shrink-0">
                  <span className="material-symbols-outlined text-text-main text-2xl">
                    description
                  </span>
                </div>

                {/* Content */}
                <div className="flex-1 min-w-0">
                  <h3 className="text-lg font-semibold text-text-main truncate">
                    {doc.filename}
                  </h3>
                  <div className="flex flex-wrap gap-4 mt-2 text-sm text-text-secondary">
                    <span className="flex items-center gap-1">
                      <span className="material-symbols-outlined text-base">
                        insert_drive_file
                      </span>
                      {doc.file_type.toUpperCase()}
                    </span>
                    <span className="flex items-center gap-1">
                      <span className="material-symbols-outlined text-base">
                        storage
                      </span>
                      {formatFileSize(doc.file_size)}
                    </span>
                    <span className="flex items-center gap-1">
                      <span className="material-symbols-outlined text-base">
                        schedule
                      </span>
                      {formatDate(doc.upload_date)}
                    </span>
                  </div>
                </div>

                {/* Status Badge */}
                <div className="shrink-0">
                  {doc.is_indexed ? (
                    <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400 text-sm font-medium">
                      <span className="material-symbols-outlined text-base">
                        check_circle
                      </span>
                      Indexed
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-400 text-sm font-medium">
                      <span className="material-symbols-outlined text-base">
                        pending
                      </span>
                      Processing
                    </span>
                  )}
                </div>

                {/* Actions */}
                <div className="flex items-center gap-2 shrink-0">
                  {/* Reindex Button */}
                  <button
                    onClick={() => handleReindex(doc)}
                    disabled={reindexingDocId === doc.doc_id}
                    className="p-2 rounded-lg text-text-secondary hover:text-primary hover:bg-primary/10 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                    title="Re-index document"
                  >
                    <span className="material-symbols-outlined text-xl">
                      {reindexingDocId === doc.doc_id
                        ? "progress_activity"
                        : "refresh"}
                    </span>
                  </button>

                  {/* Delete Button */}
                  <button
                    onClick={() => handleDelete(doc)}
                    disabled={deletingDocId === doc.doc_id}
                    className="p-2 rounded-lg text-text-secondary hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                    title="Delete document"
                  >
                    <span className="material-symbols-outlined text-xl">
                      {deletingDocId === doc.doc_id
                        ? "progress_activity"
                        : "delete"}
                    </span>
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default KnowledgeBase;
