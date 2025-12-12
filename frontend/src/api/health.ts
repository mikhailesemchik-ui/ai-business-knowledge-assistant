/**
 * Health check API
 */

import apiClient from "./client";
import type { HealthResponse } from "../types/api";

export const healthAPI = {
  /**
   * Check API health status
   */
  check: async (): Promise<HealthResponse> => {
    const { data } = await apiClient.get<HealthResponse>("/api/v1/health");
    return data;
  },
};
