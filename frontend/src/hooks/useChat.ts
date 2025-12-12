/**
 * Chat management React Query hooks
 */

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { chatAPI } from "../api/chat";
import type { ChatMessage } from "../api/chat";

/**
 * Get all chat sessions
 */
export const useChatSessions = () => {
  return useQuery({
    queryKey: ["chat", "sessions"],
    queryFn: () => chatAPI.listSessions(),
    staleTime: 30000,
  });
};

/**
 * Get single session with messages
 */
export const useChatSession = (sessionId: string | null) => {
  return useQuery({
    queryKey: ["chat", "session", sessionId],
    queryFn: () => chatAPI.getSession(sessionId!),
    enabled: !!sessionId,
    staleTime: 10000,
  });
};

/**
 * Create new session mutation
 */
export const useCreateSession = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => chatAPI.createSession(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["chat", "sessions"] });
    },
  });
};

/**
 * Add message to session mutation
 */
export const useAddMessage = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      sessionId,
      message,
    }: {
      sessionId: string;
      message: Omit<ChatMessage, "message_id" | "session_id" | "timestamp">;
    }) => chatAPI.addMessage(sessionId, message),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({
        queryKey: ["chat", "session", variables.sessionId],
      });
      queryClient.invalidateQueries({ queryKey: ["chat", "sessions"] });
    },
  });
};

/**
 * Delete session mutation
 */
export const useDeleteSession = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (sessionId: string) => chatAPI.deleteSession(sessionId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["chat", "sessions"] });
    },
  });
};

/**
 * Update session title mutation
 */
export const useUpdateSessionTitle = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      sessionId,
      title,
    }: {
      sessionId: string;
      title: string;
    }) => chatAPI.updateTitle(sessionId, title),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({
        queryKey: ["chat", "session", variables.sessionId],
      });
      queryClient.invalidateQueries({ queryKey: ["chat", "sessions"] });
    },
  });
};
