/**
 * Q&A API
 */

import apiClient from "./client";
import type { QuestionRequest, AnswerResponse } from "../types/document";

export const qaAPI = {
  /**
   * Ask a question and get AI-generated answer
   */
  ask: async (request: QuestionRequest): Promise<AnswerResponse> => {
    const { data } = await apiClient.post<AnswerResponse>(
      "/api/v1/qa/ask",
      request
    );
    return data;
  },
};
