/**
 * Chat session management API
 */

import apiClient from "./client";

export interface ChatSession {
  session_id: string;
  title?: string;
  created_at: string;
  last_active: string;
}

export interface ChatMessage {
  message_id: string;
  session_id: string;
  role: "user" | "assistant";
  content: string;
  sources?: Array<{
    doc_id: string;
    doc_name: string;
    chunk_text: string;
    page_number?: number;
    relevance_score: number;
  }>;
  timestamp: string;
}

export interface ChatSessionWithMessages {
  session: ChatSession;
  messages: ChatMessage[];
}

export const chatAPI = {
  /**
   * Create a new chat session
   */
  createSession: async (): Promise<ChatSession> => {
    const { data } = await apiClient.post<ChatSession>(
      "/api/v1/chat/sessions"
    );
    return data;
  },

  /**
   * List all chat sessions
   */
  listSessions: async (limit: number = 50): Promise<ChatSession[]> => {
    const { data } = await apiClient.get<ChatSession[]>(
      "/api/v1/chat/sessions",
      { params: { limit } }
    );
    return data;
  },

  /**
   * Get session with messages
   */
  getSession: async (
    sessionId: string
  ): Promise<ChatSessionWithMessages> => {
    const { data } = await apiClient.get<ChatSessionWithMessages>(
      `/api/v1/chat/sessions/${sessionId}`
    );
    return data;
  },

  /**
   * Add message to session
   */
  addMessage: async (
    sessionId: string,
    message: Omit<ChatMessage, "message_id" | "session_id" | "timestamp">
  ): Promise<ChatMessage> => {
    const { data } = await apiClient.post<ChatMessage>(
      `/api/v1/chat/sessions/${sessionId}/messages`,
      message
    );
    return data;
  },

  /**
   * Update session title
   */
  updateTitle: async (sessionId: string, title: string): Promise<void> => {
    await apiClient.patch(
      `/api/v1/chat/sessions/${sessionId}/title`,
      null,
      { params: { title } }
    );
  },

  /**
   * Delete session
   */
  deleteSession: async (sessionId: string): Promise<void> => {
    await apiClient.delete(`/api/v1/chat/sessions/${sessionId}`);
  },
};
