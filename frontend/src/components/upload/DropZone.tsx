import React, { useCallback, useState } from "react";

export interface DropZoneProps {
  onFilesSelected: (files: File[]) => void;
  accept?: string;
  maxFiles?: number;
  disabled?: boolean;
}

const DropZone: React.FC<DropZoneProps> = ({
  onFilesSelected,
  accept = ".pdf,.docx,.txt,.md",
  maxFiles = 10,
  disabled = false,
}) => {
  const [isDragging, setIsDragging] = useState(false);

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
  }, []);

  const handleDragIn = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.dataTransfer.items && e.dataTransfer.items.length > 0) {
      setIsDragging(true);
    }
  }, []);

  const handleDragOut = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      setIsDragging(false);

      if (disabled) return;

      const files = Array.from(e.dataTransfer.files);
      if (files.length > 0) {
        onFilesSelected(files.slice(0, maxFiles));
      }
    },
    [disabled, maxFiles, onFilesSelected]
  );

  const handleFileInput = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      if (disabled) return;

      const files = e.target.files ? Array.from(e.target.files) : [];
      if (files.length > 0) {
        onFilesSelected(files.slice(0, maxFiles));
      }
      // Reset input so same file can be selected again
      e.target.value = "";
    },
    [disabled, maxFiles, onFilesSelected]
  );

  return (
    <div
      className={`relative border-2 border-dashed rounded-2xl p-12 text-center transition-all ${
        isDragging
          ? "border-primary bg-primary/5"
          : "border-border-light dark:border-border-dark hover:border-primary/50"
      } ${disabled ? "opacity-50 cursor-not-allowed" : "cursor-pointer"}`}
      onDragEnter={handleDragIn}
      onDragLeave={handleDragOut}
      onDragOver={handleDrag}
      onDrop={handleDrop}
    >
      <input
        type="file"
        id="file-upload"
        className="hidden"
        accept={accept}
        multiple
        onChange={handleFileInput}
        disabled={disabled}
      />
      <label
        htmlFor="file-upload"
        className={`flex flex-col items-center ${
          disabled ? "cursor-not-allowed" : "cursor-pointer"
        }`}
      >
        <div className="size-16 rounded-full bg-primary/20 flex items-center justify-center mb-4">
          <span className="material-symbols-outlined text-text-main text-4xl">
            upload_file
          </span>
        </div>
        <h3 className="text-xl font-bold text-text-main mb-2">
          {isDragging ? "Drop files here" : "Upload Documents"}
        </h3>
        <p className="text-text-secondary mb-4">
          Drag and drop files here, or click to browse
        </p>
        <p className="text-sm text-text-secondary">
          Supported formats: PDF, DOCX, TXT, MD (max {maxFiles} files)
        </p>
      </label>
    </div>
  );
};

export default DropZone;
