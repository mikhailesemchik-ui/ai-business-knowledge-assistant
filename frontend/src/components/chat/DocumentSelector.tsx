import React from "react";
import type { DocumentListItem } from "../../types/document";

export interface DocumentSelectorProps {
  documents: DocumentListItem[];
  selectedDocIds: string[];
  onSelectionChange: (docIds: string[]) => void;
}

const DocumentSelector: React.FC<DocumentSelectorProps> = ({
  documents,
  selectedDocIds,
  onSelectionChange,
}) => {
  const indexedDocs = documents.filter((d) => d.is_indexed);

  const toggleDocument = (docId: string) => {
    if (selectedDocIds.includes(docId)) {
      onSelectionChange(selectedDocIds.filter((id) => id !== docId));
    } else {
      onSelectionChange([...selectedDocIds, docId]);
    }
  };

  const toggleAll = () => {
    if (selectedDocIds.length === indexedDocs.length) {
      onSelectionChange([]);
    } else {
      onSelectionChange(indexedDocs.map((d) => d.doc_id));
    }
  };

  if (indexedDocs.length === 0) {
    return (
      <div className="bg-surface-light dark:bg-surface-dark rounded-2xl p-4 border border-border-light dark:border-border-dark">
        <p className="text-sm text-text-secondary text-center">
          No indexed documents available. Upload documents first.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-surface-light dark:bg-surface-dark rounded-2xl border border-border-light dark:border-border-dark">
      <div className="p-4 border-b border-border-light dark:border-border-dark flex items-center justify-between">
        <h3 className="text-sm font-semibold text-text-main">
          Search in Documents ({selectedDocIds.length}/{indexedDocs.length})
        </h3>
        <button
          onClick={toggleAll}
          className="text-xs text-primary hover:text-primary-hover font-medium"
        >
          {selectedDocIds.length === indexedDocs.length
            ? "Deselect All"
            : "Select All"}
        </button>
      </div>
      <div className="p-2 max-h-[300px] overflow-y-auto">
        {indexedDocs.map((doc) => (
          <label
            key={doc.doc_id}
            className="flex items-center gap-3 p-3 rounded-xl hover:bg-background-light dark:hover:bg-background-dark cursor-pointer transition-colors"
          >
            <input
              type="checkbox"
              checked={selectedDocIds.includes(doc.doc_id)}
              onChange={() => toggleDocument(doc.doc_id)}
              className="size-4 rounded border-border-light dark:border-border-dark text-primary focus:ring-primary"
            />
            <div className="flex items-center gap-2 flex-1 min-w-0">
              <span className="material-symbols-outlined text-text-secondary text-lg">
                description
              </span>
              <span className="text-sm text-text-main truncate">
                {doc.filename}
              </span>
            </div>
            <span className="text-xs text-text-secondary uppercase">
              {doc.file_type}
            </span>
          </label>
        ))}
      </div>
    </div>
  );
};

export default DocumentSelector;
