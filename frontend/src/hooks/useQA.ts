/**
 * Q&A React Query hooks
 */

import { useMutation } from "@tanstack/react-query";
import { qaAPI } from "../api";
import type { QuestionRequest } from "../types/document";

/**
 * Ask a question mutation
 */
export const useAskQuestion = () => {
  return useMutation({
    mutationFn: (request: QuestionRequest) => qaAPI.ask(request),
  });
};
