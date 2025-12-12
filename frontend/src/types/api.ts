/**
 * API request and response types matching backend Pydantic models
 */

export interface ApiError {
  detail: string;
}

export interface HealthResponse {
  status: string;
  service?: string;
  version?: string;
}

export interface PaginationParams {
  skip?: number;
  limit?: number;
}
