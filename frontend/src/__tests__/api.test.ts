import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import axios from "axios";

// Mock axios before importing apiClient
vi.mock("axios", () => {
  const mockAxiosInstance = {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
    interceptors: {
      request: { use: vi.fn() },
      response: { use: vi.fn() },
    },
  };

  return {
    default: {
      create: vi.fn(() => mockAxiosInstance),
    },
    AxiosError: class AxiosError extends Error {},
  };
});

// Mock environment
vi.mock("../config/env", () => ({
  env: {
    apiBaseUrl: "http://localhost:8000",
    apiTimeout: 30000,
    isDevelopment: false,
  },
}));

describe("API Client", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  afterEach(() => {
    vi.resetModules();
  });

  describe("Configuration", () => {
    it("creates axios instance with correct base configuration", async () => {
      // Import fresh module
      await import("../api/client");

      expect(axios.create).toHaveBeenCalledWith(
        expect.objectContaining({
          baseURL: "http://localhost:8000",
          timeout: 30000,
          headers: {
            "Content-Type": "application/json",
          },
        })
      );
    });

    it("sets up request interceptors", async () => {
      const { apiClient } = await import("../api/client");

      expect(apiClient.interceptors.request.use).toHaveBeenCalled();
    });

    it("sets up response interceptors", async () => {
      const { apiClient } = await import("../api/client");

      expect(apiClient.interceptors.response.use).toHaveBeenCalled();
    });
  });

  describe("API Methods Existence", () => {
    it("exports apiClient instance", async () => {
      const { apiClient } = await import("../api/client");

      expect(apiClient).toBeDefined();
      expect(apiClient.get).toBeDefined();
      expect(apiClient.post).toBeDefined();
      expect(apiClient.put).toBeDefined();
      expect(apiClient.delete).toBeDefined();
    });
  });
});

describe("API Modules", () => {
  describe("Documents API", () => {
    it("exports document-related methods", async () => {
      const { documentsAPI } = await import("../api/documents");

      expect(documentsAPI).toBeDefined();
      expect(documentsAPI.upload).toBeDefined();
      expect(documentsAPI.list).toBeDefined();
      expect(documentsAPI.getById).toBeDefined();
      expect(documentsAPI.delete).toBeDefined();
    });
  });

  describe("QA API", () => {
    it("exports QA-related methods", async () => {
      const { qaAPI } = await import("../api/qa");

      expect(qaAPI).toBeDefined();
      expect(qaAPI.ask).toBeDefined();
    });
  });

  describe("Chat API", () => {
    it("exports chat-related methods", async () => {
      const { chatAPI } = await import("../api/chat");

      expect(chatAPI).toBeDefined();
      expect(chatAPI.createSession).toBeDefined();
      expect(chatAPI.listSessions).toBeDefined();
      expect(chatAPI.getSession).toBeDefined();
      expect(chatAPI.addMessage).toBeDefined();
    });
  });

  describe("Health API", () => {
    it("exports health check method", async () => {
      const { healthAPI } = await import("../api/health");

      expect(healthAPI).toBeDefined();
      expect(healthAPI.check).toBeDefined();
    });
  });
});
