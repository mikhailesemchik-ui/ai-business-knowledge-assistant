import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Button } from "../components/ui";
import { DropZone, DocumentsTable } from "../components/upload";
import { useDocuments, useUploadDocument } from "../hooks";

const Upload: React.FC = () => {
  const navigate = useNavigate();
  const [uploadProgress, setUploadProgress] = useState<number>(0);
  const [uploadingFile, setUploadingFile] = useState<string | null>(null);

  // Fetch documents list
  const { data: documents, isLoading: docsLoading } = useDocuments({
    skip: 0,
    limit: 100,
  });

  // Upload mutation
  const uploadMutation = useUploadDocument();

  const handleFilesSelected = async (files: File[]) => {
    // Validate file types
    const allowedTypes = [".pdf", ".docx", ".txt", ".md"];
    const invalidFiles = files.filter((file) => {
      const ext = "." + file.name.split(".").pop()?.toLowerCase();
      return !allowedTypes.includes(ext);
    });

    if (invalidFiles.length > 0) {
      alert(
        `Invalid file type(s): ${invalidFiles.map((f) => f.name).join(", ")}\n\nOnly PDF, DOCX, TXT, and MD files are allowed.`
      );
      return;
    }

    // Upload files one by one
    for (const file of files) {
      try {
        setUploadingFile(file.name);
        setUploadProgress(0);

        await uploadMutation.mutateAsync({
          file,
          onProgress: (progress) => {
            setUploadProgress(progress);
          },
        });

        // Small delay to show 100% progress
        await new Promise((resolve) => setTimeout(resolve, 500));
      } catch (error) {
        alert(
          `Failed to upload ${file.name}: ${
            (error as Error).message || "Unknown error"
          }`
        );
        console.error("Upload error:", error);
      }
    }

    // Reset progress
    setUploadingFile(null);
    setUploadProgress(0);
  };

  return (
    <div className="flex flex-col gap-8">
      {/* Page Header */}
      <header className="flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <button
              onClick={() => navigate("/")}
              className="text-text-secondary hover:text-text-main transition-colors"
            >
              <span className="material-symbols-outlined">arrow_back</span>
            </button>
            <h1 className="text-4xl font-bold text-text-main tracking-tight">
              Upload Documents
            </h1>
          </div>
          <p className="text-text-secondary text-base">
            Add documents to your knowledge base
          </p>
        </div>
      </header>

      {/* Upload Area */}
      <section>
        <DropZone
          onFilesSelected={handleFilesSelected}
          disabled={uploadMutation.isPending}
        />

        {/* Upload Progress */}
        {uploadingFile && (
          <div className="mt-6 bg-surface-light dark:bg-surface-dark rounded-2xl p-6 border border-border-light dark:border-border-dark">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-3">
                <span className="material-symbols-outlined text-primary animate-spin">
                  progress_activity
                </span>
                <div>
                  <p className="text-sm font-medium text-text-main">
                    Uploading {uploadingFile}
                  </p>
                  <p className="text-xs text-text-secondary">
                    {uploadProgress}% complete
                  </p>
                </div>
              </div>
              <span className="text-sm font-medium text-text-main">
                {uploadProgress}%
              </span>
            </div>
            <div className="w-full bg-border-light dark:bg-border-dark rounded-full h-2">
              <div
                className="bg-primary h-2 rounded-full transition-all duration-300"
                style={{ width: `${uploadProgress}%` }}
              />
            </div>
          </div>
        )}

        {/* Success Message */}
        {uploadMutation.isSuccess && !uploadingFile && (
          <div className="mt-6 bg-success/10 border border-success/20 rounded-2xl p-4 flex items-start gap-3">
            <span className="material-symbols-outlined text-success">
              check_circle
            </span>
            <div>
              <p className="text-sm font-medium text-text-main">
                Upload successful!
              </p>
              <p className="text-sm text-text-secondary">
                Your document has been uploaded and is being processed.
              </p>
            </div>
          </div>
        )}
      </section>

      {/* Documents List */}
      <section>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-text-main">
            Uploaded Documents ({documents?.length || 0})
          </h2>
          <Button
            variant="secondary"
            size="sm"
            icon="refresh"
            onClick={() => window.location.reload()}
          >
            Refresh
          </Button>
        </div>

        <DocumentsTable documents={documents || []} isLoading={docsLoading} />
      </section>

      {/* Info Cards */}
      <section className="grid grid-cols-1 md:grid-cols-3 gap-4 pb-10">
        <div className="bg-surface-light dark:bg-surface-dark rounded-2xl p-6 border border-border-light dark:border-border-dark">
          <div className="size-12 rounded-full bg-blue-50 flex items-center justify-center mb-4">
            <span className="material-symbols-outlined text-blue-500">
              description
            </span>
          </div>
          <h3 className="text-base font-semibold text-text-main mb-2">
            Supported Formats
          </h3>
          <p className="text-sm text-text-secondary">
            PDF, DOCX, TXT, and Markdown files are supported for upload.
          </p>
        </div>

        <div className="bg-surface-light dark:bg-surface-dark rounded-2xl p-6 border border-border-light dark:border-border-dark">
          <div className="size-12 rounded-full bg-purple-50 flex items-center justify-center mb-4">
            <span className="material-symbols-outlined text-purple-500">
              auto_awesome
            </span>
          </div>
          <h3 className="text-base font-semibold text-text-main mb-2">
            Auto-Indexing
          </h3>
          <p className="text-sm text-text-secondary">
            Documents are automatically indexed and ready for Q&A in seconds.
          </p>
        </div>

        <div className="bg-surface-light dark:bg-surface-dark rounded-2xl p-6 border border-border-light dark:border-border-dark">
          <div className="size-12 rounded-full bg-green-50 flex items-center justify-center mb-4">
            <span className="material-symbols-outlined text-green-500">
              search
            </span>
          </div>
          <h3 className="text-base font-semibold text-text-main mb-2">
            Instant Search
          </h3>
          <p className="text-sm text-text-secondary">
            Search across all your documents instantly with AI-powered search.
          </p>
        </div>
      </section>
    </div>
  );
};

export default Upload;
