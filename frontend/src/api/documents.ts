/**
 * Document management API
 */

import apiClient from "./client";
import type {
  DocumentListItem,
  DocumentMetadata,
  DocumentUploadResponse,
} from "../types/document";
import type { PaginationParams } from "../types/api";

export const documentsAPI = {
  /**
   * Get list of documents with pagination
   */
  list: async (params?: PaginationParams): Promise<DocumentListItem[]> => {
    const { data } = await apiClient.get<DocumentListItem[]>("/api/v1/docs", {
      params,
    });
    return data;
  },

  /**
   * Get single document by ID
   */
  getById: async (docId: string): Promise<DocumentMetadata> => {
    const { data } = await apiClient.get<DocumentMetadata>(
      `/api/v1/docs/${docId}`
    );
    return data;
  },

  /**
   * Upload a document
   */
  upload: async (
    file: File,
    onProgress?: (progress: number) => void
  ): Promise<DocumentUploadResponse> => {
    const formData = new FormData();
    formData.append("file", file);

    const { data } = await apiClient.post<DocumentUploadResponse>(
      "/api/v1/docs/upload",
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
        onUploadProgress: (progressEvent) => {
          if (progressEvent.total && onProgress) {
            const progress = Math.round(
              (progressEvent.loaded * 100) / progressEvent.total
            );
            onProgress(progress);
          }
        },
      }
    );

    return data;
  },

  /**
   * Delete a document
   */
  delete: async (docId: string): Promise<void> => {
    await apiClient.delete(`/api/v1/docs/${docId}`);
  },
};
