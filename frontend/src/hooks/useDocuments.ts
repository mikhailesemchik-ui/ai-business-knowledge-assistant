/**
 * Document management React Query hooks
 */

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { documentsAPI } from "../api";
import type { PaginationParams } from "../types/api";

/**
 * Get list of documents
 */
export const useDocuments = (params?: PaginationParams) => {
  return useQuery({
    queryKey: ["documents", params],
    queryFn: () => documentsAPI.list(params),
    staleTime: 30000, // Consider fresh for 30 seconds
  });
};

/**
 * Get single document by ID
 */
export const useDocument = (docId: string | undefined) => {
  return useQuery({
    queryKey: ["documents", docId],
    queryFn: () => documentsAPI.getById(docId!),
    enabled: !!docId, // Only run if docId is provided
  });
};

/**
 * Upload document mutation
 */
export const useUploadDocument = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      file,
      onProgress,
    }: {
      file: File;
      onProgress?: (progress: number) => void;
    }) => documentsAPI.upload(file, onProgress),
    onSuccess: () => {
      // Invalidate documents list to refetch
      queryClient.invalidateQueries({ queryKey: ["documents"] });
    },
  });
};

/**
 * Delete document mutation
 */
export const useDeleteDocument = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (docId: string) => documentsAPI.delete(docId),
    onSuccess: () => {
      // Invalidate documents list to refetch
      queryClient.invalidateQueries({ queryKey: ["documents"] });
    },
  });
};
