/**
 * Axios client with base configuration and interceptors
 */

import axios, { AxiosError } from "axios";
import type { AxiosInstance, AxiosResponse } from "axios";
import { env } from "../config/env";
import type { ApiError } from "../types/api";

interface EnhancedError extends Error {
  status?: number;
  originalError?: AxiosError<ApiError>;
}

// Create axios instance
export const apiClient: AxiosInstance = axios.create({
  baseURL: env.apiBaseUrl,
  timeout: env.apiTimeout,
  headers: {
    "Content-Type": "application/json",
  },
});

// Request interceptor - add auth tokens here if needed
apiClient.interceptors.request.use(
  (config) => {
    // Log requests in development
    if (env.isDevelopment) {
      console.log(`[API Request] ${config.method?.toUpperCase()} ${config.url}`, {
        params: config.params,
        data: config.data,
      });
    }

    return config;
  },
  (error) => {
    console.error("[API Request Error]", error);
    return Promise.reject(error);
  }
);

// Response interceptor - handle errors globally
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    // Log responses in development
    if (env.isDevelopment) {
      console.log(`[API Response] ${response.config.url}`, response.data);
    }
    return response;
  },
  (error: AxiosError<ApiError>) => {
    // Extract error message
    const errorMessage =
      error.response?.data?.detail ||
      error.message ||
      "An unexpected error occurred";

    // Log errors
    console.error("[API Error]", {
      url: error.config?.url,
      status: error.response?.status,
      message: errorMessage,
    });

    // Create user-friendly error
    const enhancedError: EnhancedError = new Error(errorMessage);
    enhancedError.status = error.response?.status;
    enhancedError.originalError = error;

    return Promise.reject(enhancedError);
  }
);

export default apiClient;
