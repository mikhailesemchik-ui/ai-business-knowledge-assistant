import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useDocuments } from "../hooks";

const Settings: React.FC = () => {
  const navigate = useNavigate();
  const { data: documents } = useDocuments({ skip: 0, limit: 1000 });

  // Temperature setting (stored in localStorage)
  const [temperature, setTemperature] = useState<number>(() => {
    const saved = localStorage.getItem("qa_temperature");
    return saved ? parseFloat(saved) : 0.0;
  });

  // System info states
  const [systemInfo, setSystemInfo] = useState({
    totalDocs: 0,
    indexedDocs: 0,
    totalChunks: 0,
    storageUsed: 0,
    lastRefresh: new Date().toISOString(),
  });

  const [isLoadingInfo, setIsLoadingInfo] = useState(false);
  const [isReindexing, setIsReindexing] = useState(false);
  const [isClearingDocs, setIsClearingDocs] = useState(false);
  const [isResettingVector, setIsResettingVector] = useState(false);

  // Calculate system info from documents
  useEffect(() => {
    if (documents) {
      const totalDocs = documents.length;
      const indexedDocs = documents.filter((d) => d.is_indexed).length;
      const storageUsed = documents.reduce((acc, d) => acc + d.file_size, 0);

      setSystemInfo((prev) => ({
        ...prev,
        totalDocs,
        indexedDocs,
        storageUsed,
      }));
    }
  }, [documents]);

  // Fetch vector store stats
  const fetchVectorStats = async () => {
    setIsLoadingInfo(true);
    try {
      // This would call a backend endpoint to get vector store stats
      // For now, we'll use a placeholder
      const response = await fetch("http://localhost:8000/api/v1/system/stats");
      if (response.ok) {
        const data = await response.json();
        setSystemInfo((prev) => ({
          ...prev,
          totalChunks: data.total_chunks || 0,
          lastRefresh: new Date().toISOString(),
        }));
      }
    } catch (error) {
      console.error("Failed to fetch vector stats:", error);
    } finally {
      setIsLoadingInfo(false);
    }
  };

  useEffect(() => {
    fetchVectorStats();
  }, []);

  const handleTemperatureChange = (value: number) => {
    setTemperature(value);
    localStorage.setItem("qa_temperature", value.toString());
  };

  const handleReindexAll = async () => {
    const confirmed = window.confirm(
      `Are you sure you want to re-index all ${documents?.length || 0} documents? This may take several minutes.`
    );

    if (!confirmed) return;

    setIsReindexing(true);
    try {
      const docIds = documents?.map((d) => d.doc_id) || [];
      let successCount = 0;
      let failCount = 0;

      for (const docId of docIds) {
        try {
          const response = await fetch(
            `http://localhost:8000/api/v1/docs/${docId}/reindex`,
            { method: "POST" }
          );
          if (response.ok) {
            successCount++;
          } else {
            failCount++;
          }
        } catch (error) {
          failCount++;
        }
      }

      alert(
        `Re-indexing complete!\n✓ Success: ${successCount}\n✗ Failed: ${failCount}`
      );
      window.location.reload();
    } catch (error) {
      alert(`Failed to re-index documents: ${(error as Error).message}`);
    } finally {
      setIsReindexing(false);
    }
  };

  const handleClearAllDocuments = async () => {
    const confirmed = window.confirm(
      `⚠️ WARNING: This will delete all ${documents?.length || 0} documents and their data.\n\nThis action CANNOT be undone!\n\nType "DELETE" in the next prompt to confirm.`
    );

    if (!confirmed) return;

    const confirmText = window.prompt('Type "DELETE" to confirm:');
    if (confirmText !== "DELETE") {
      alert("Deletion cancelled.");
      return;
    }

    setIsClearingDocs(true);
    try {
      const docIds = documents?.map((d) => d.doc_id) || [];
      let successCount = 0;

      for (const docId of docIds) {
        try {
          const response = await fetch(
            `http://localhost:8000/api/v1/docs/${docId}`,
            { method: "DELETE" }
          );
          if (response.ok) {
            successCount++;
          }
        } catch (error) {
          console.error(`Failed to delete ${docId}:`, error);
        }
      }

      alert(`Deleted ${successCount} documents`);
      window.location.reload();
    } catch (error) {
      alert(`Failed to clear documents: ${(error as Error).message}`);
    } finally {
      setIsClearingDocs(false);
    }
  };

  const handleResetVectorStore = async () => {
    const confirmed = window.confirm(
      "⚠️ WARNING: This will reset the vector store, removing all indexed chunks.\n\nDocuments will remain uploaded but will need to be re-indexed.\n\nThis action CANNOT be undone!\n\nAre you sure?"
    );

    if (!confirmed) return;

    setIsResettingVector(true);
    try {
      const response = await fetch(
        "http://localhost:8000/api/v1/system/reset-vector-store",
        { method: "POST" }
      );

      if (response.ok) {
        alert("Vector store reset successfully");
        fetchVectorStats();
      } else {
        throw new Error("Failed to reset vector store");
      }
    } catch (error) {
      alert(`Failed to reset vector store: ${(error as Error).message}`);
    } finally {
      setIsResettingVector(false);
    }
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return "0 B";
    const k = 1024;
    const sizes = ["B", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${parseFloat((bytes / Math.pow(k, i)).toFixed(2))} ${sizes[i]}`;
  };

  const getTemperatureLabel = (temp: number): string => {
    if (temp === 0) return "Factual (Recommended)";
    if (temp <= 0.3) return "Mostly Factual";
    if (temp <= 0.5) return "Balanced";
    if (temp <= 0.7) return "Creative";
    return "Very Creative";
  };

  return (
    <div className="space-y-6 max-w-4xl">
      {/* Header */}
      <header className="flex items-center gap-2">
        <button
          onClick={() => navigate("/")}
          className="text-text-secondary hover:text-text-main transition-colors"
        >
          <span className="material-symbols-outlined">arrow_back</span>
        </button>
        <div>
          <h1 className="text-4xl font-bold text-text-main tracking-tight">
            Settings
          </h1>
          <p className="text-text-secondary text-base">
            Configure your AI assistant
          </p>
        </div>
      </header>

      {/* Q&A Settings */}
      <div className="bg-surface-light dark:bg-surface-dark rounded-2xl border border-border-light dark:border-border-dark p-6">
        <div className="flex items-center gap-2 mb-4">
          <span className="material-symbols-outlined text-primary">tune</span>
          <h2 className="text-xl font-semibold text-text-main">
            Q&A Settings
          </h2>
        </div>

        <div className="space-y-4">
          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="text-sm font-medium text-text-main">
                Response Creativity (Temperature)
              </label>
              <span className="text-sm font-semibold text-primary">
                {temperature.toFixed(1)} - {getTemperatureLabel(temperature)}
              </span>
            </div>
            <input
              type="range"
              min="0"
              max="1"
              step="0.1"
              value={temperature}
              onChange={(e) => handleTemperatureChange(parseFloat(e.target.value))}
              className="w-full h-2 bg-border-light dark:bg-border-dark rounded-lg appearance-none cursor-pointer accent-primary"
            />
            <div className="flex justify-between text-xs text-text-secondary mt-1">
              <span>0.0 - Factual</span>
              <span>1.0 - Creative</span>
            </div>
            <p className="text-sm text-text-secondary mt-2">
              Lower values (0.0-0.3) make responses more focused and deterministic.
              Higher values (0.7-1.0) make responses more creative and varied.
              Recommended: 0.0 for factual document Q&A.
            </p>
          </div>
        </div>
      </div>

      {/* System Info */}
      <div className="bg-surface-light dark:bg-surface-dark rounded-2xl border border-border-light dark:border-border-dark p-6">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <span className="material-symbols-outlined text-primary">info</span>
            <h2 className="text-xl font-semibold text-text-main">
              System Information
            </h2>
          </div>
          <button
            onClick={fetchVectorStats}
            disabled={isLoadingInfo}
            className="px-3 py-1 rounded-lg text-sm text-primary hover:bg-primary/10 transition-colors disabled:opacity-50"
          >
            {isLoadingInfo ? "Refreshing..." : "Refresh"}
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="p-4 rounded-xl bg-background-light dark:bg-background-dark">
            <div className="flex items-center gap-2 mb-1">
              <span className="material-symbols-outlined text-text-secondary text-lg">
                description
              </span>
              <span className="text-sm text-text-secondary">
                Total Documents
              </span>
            </div>
            <p className="text-2xl font-bold text-text-main">
              {systemInfo.totalDocs}
            </p>
          </div>

          <div className="p-4 rounded-xl bg-background-light dark:bg-background-dark">
            <div className="flex items-center gap-2 mb-1">
              <span className="material-symbols-outlined text-text-secondary text-lg">
                check_circle
              </span>
              <span className="text-sm text-text-secondary">
                Indexed Documents
              </span>
            </div>
            <p className="text-2xl font-bold text-text-main">
              {systemInfo.indexedDocs}
            </p>
          </div>

          <div className="p-4 rounded-xl bg-background-light dark:bg-background-dark">
            <div className="flex items-center gap-2 mb-1">
              <span className="material-symbols-outlined text-text-secondary text-lg">
                dataset
              </span>
              <span className="text-sm text-text-secondary">
                Total Chunks
              </span>
            </div>
            <p className="text-2xl font-bold text-text-main">
              {systemInfo.totalChunks}
            </p>
          </div>

          <div className="p-4 rounded-xl bg-background-light dark:bg-background-dark">
            <div className="flex items-center gap-2 mb-1">
              <span className="material-symbols-outlined text-text-secondary text-lg">
                storage
              </span>
              <span className="text-sm text-text-secondary">Storage Used</span>
            </div>
            <p className="text-2xl font-bold text-text-main">
              {formatFileSize(systemInfo.storageUsed)}
            </p>
          </div>
        </div>
      </div>

      {/* Data Management */}
      <div className="bg-surface-light dark:bg-surface-dark rounded-2xl border border-border-light dark:border-border-dark p-6">
        <div className="flex items-center gap-2 mb-4">
          <span className="material-symbols-outlined text-primary">
            manage_accounts
          </span>
          <h2 className="text-xl font-semibold text-text-main">
            Data Management
          </h2>
        </div>

        <div className="space-y-3">
          {/* Re-index All */}
          <div className="flex items-start justify-between p-4 rounded-xl bg-background-light dark:bg-background-dark">
            <div className="flex-1">
              <h3 className="font-medium text-text-main mb-1">
                Re-index All Documents
              </h3>
              <p className="text-sm text-text-secondary">
                Re-process and re-index all uploaded documents. Use this if
                documents failed to index or after system updates.
              </p>
            </div>
            <button
              onClick={handleReindexAll}
              disabled={isReindexing || !documents?.length}
              className="ml-4 px-4 py-2 rounded-lg bg-primary hover:bg-primary-hover text-black font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed shrink-0"
            >
              {isReindexing ? "Re-indexing..." : "Re-index All"}
            </button>
          </div>

          {/* Reset Vector Store */}
          <div className="flex items-start justify-between p-4 rounded-xl bg-background-light dark:bg-background-dark">
            <div className="flex-1">
              <h3 className="font-medium text-text-main mb-1">
                Reset Vector Store
              </h3>
              <p className="text-sm text-text-secondary">
                Clear all indexed chunks from the vector store. Documents remain
                uploaded but need to be re-indexed.
              </p>
            </div>
            <button
              onClick={handleResetVectorStore}
              disabled={isResettingVector}
              className="ml-4 px-4 py-2 rounded-lg bg-yellow-500 hover:bg-yellow-600 text-white font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed shrink-0"
            >
              {isResettingVector ? "Resetting..." : "Reset Store"}
            </button>
          </div>

          {/* Clear All Documents */}
          <div className="flex items-start justify-between p-4 rounded-xl bg-background-light dark:bg-background-dark border-2 border-red-500/20">
            <div className="flex-1">
              <h3 className="font-medium text-red-500 mb-1">
                Clear All Documents
              </h3>
              <p className="text-sm text-text-secondary">
                ⚠️ Permanently delete all documents, files, and indexed data.
                This action cannot be undone!
              </p>
            </div>
            <button
              onClick={handleClearAllDocuments}
              disabled={isClearingDocs || !documents?.length}
              className="ml-4 px-4 py-2 rounded-lg bg-red-500 hover:bg-red-600 text-white font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed shrink-0"
            >
              {isClearingDocs ? "Deleting..." : "Clear All"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Settings;
