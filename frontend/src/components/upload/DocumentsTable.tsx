import React, { useState } from "react";
import { Badge } from "../ui";
import type { DocumentListItem } from "../../types/document";
import { useDeleteDocument } from "../../hooks";

export interface DocumentsTableProps {
  documents: DocumentListItem[];
  isLoading?: boolean;
}

const DocumentsTable: React.FC<DocumentsTableProps> = ({
  documents,
  isLoading = false,
}) => {
  const [deletingDocId, setDeletingDocId] = useState<string | null>(null);
  const deleteMutation = useDeleteDocument();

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

  if (isLoading) {
    return (
      <div className="bg-surface-light dark:bg-surface-dark rounded-2xl p-8 text-center">
        <span className="material-symbols-outlined text-6xl text-primary animate-spin">
          progress_activity
        </span>
        <p className="mt-4 text-text-secondary">Loading documents...</p>
      </div>
    );
  }

  if (documents.length === 0) {
    return (
      <div className="bg-surface-light dark:bg-surface-dark rounded-2xl p-8 text-center border border-border-light dark:border-border-dark">
        <span className="material-symbols-outlined text-6xl text-text-secondary mb-4">
          folder_open
        </span>
        <p className="text-text-secondary">No documents uploaded yet</p>
      </div>
    );
  }

  return (
    <div className="bg-surface-light dark:bg-surface-dark rounded-2xl overflow-hidden border border-border-light dark:border-border-dark">
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-background-light dark:bg-background-dark border-b border-border-light dark:border-border-dark">
            <tr>
              <th className="px-6 py-4 text-left text-xs font-semibold text-text-secondary uppercase tracking-wider">
                Document
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-text-secondary uppercase tracking-wider">
                Type
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-text-secondary uppercase tracking-wider">
                Size
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-text-secondary uppercase tracking-wider">
                Upload Date
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-text-secondary uppercase tracking-wider">
                Status
              </th>
              <th className="px-6 py-4 text-right text-xs font-semibold text-text-secondary uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border-light dark:divide-border-dark">
            {documents.map((doc) => (
              <tr
                key={doc.doc_id}
                className="hover:bg-background-light dark:hover:bg-background-dark transition-colors"
              >
                <td className="px-6 py-4">
                  <div className="flex items-center gap-3">
                    <div className="size-10 rounded-lg bg-primary/20 flex items-center justify-center shrink-0">
                      <span className="material-symbols-outlined text-text-main text-xl">
                        description
                      </span>
                    </div>
                    <div className="min-w-0">
                      <p className="text-sm font-medium text-text-main truncate">
                        {doc.filename}
                      </p>
                    </div>
                  </div>
                </td>
                <td className="px-6 py-4">
                  <span className="text-sm text-text-secondary uppercase">
                    {doc.file_type}
                  </span>
                </td>
                <td className="px-6 py-4">
                  <span className="text-sm text-text-secondary">
                    {formatFileSize(doc.file_size)}
                  </span>
                </td>
                <td className="px-6 py-4">
                  <span className="text-sm text-text-secondary">
                    {formatDate(doc.upload_date)}
                  </span>
                </td>
                <td className="px-6 py-4">
                  <Badge
                    variant={doc.is_indexed ? "success" : "warning"}
                    size="md"
                  >
                    {doc.is_indexed ? "Indexed" : "Processing"}
                  </Badge>
                </td>
                <td className="px-6 py-4 text-right">
                  <button
                    onClick={() => handleDelete(doc)}
                    disabled={deletingDocId === doc.doc_id}
                    className="p-2 rounded-lg text-text-secondary hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                    title="Delete document"
                  >
                    <span className="material-symbols-outlined text-xl">
                      {deletingDocId === doc.doc_id ? "progress_activity" : "delete"}
                    </span>
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default DocumentsTable;
