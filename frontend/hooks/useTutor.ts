"use client";

import { useCallback, useState } from "react";
import { apiGet, apiPost } from "@/lib/api";
import type { Conversation, TutorMessage } from "@/types";

export function useTutor() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [messages, setMessages] = useState<TutorMessage[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchConversations = useCallback(async () => {
    setLoading(true);
    try {
      const res = await apiGet<{ data: Conversation[] }>("/tutor/conversations");
      setConversations(res.data);
    } catch {
      // Handle error
    } finally {
      setLoading(false);
    }
  }, []);

  const createConversation = useCallback(async (lessonId?: string, courseId?: string) => {
    const res = await apiPost<{ data: Conversation }>("/tutor/conversations", {
      lesson_id: lessonId,
      course_id: courseId,
    });
    return res.data;
  }, []);

  const sendMessage = useCallback(async (conversationId: string, content: string) => {
    const res = await apiPost<{ data: { content: string; citations: unknown[] } }>(
      "/tutor/completions",
      { conversation_id: conversationId, content }
    );
    return res.data;
  }, []);

  const fetchMessages = useCallback(async (conversationId: string) => {
    const res = await apiGet<{ data: { messages: TutorMessage[] } }>(
      `/tutor/conversations/${conversationId}`
    );
    setMessages(res.data.messages || []);
  }, []);

  return {
    conversations,
    messages,
    loading,
    fetchConversations,
    createConversation,
    sendMessage,
    fetchMessages,
  };
}
