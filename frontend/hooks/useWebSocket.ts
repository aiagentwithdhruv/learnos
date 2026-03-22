"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { WS_URL } from "@/lib/constants";

interface UseWebSocketOptions {
  conversationId: string;
  onToken?: (token: string) => void;
  onComplete?: (data: { message_id: string; citations: unknown[]; confidence: number }) => void;
  onError?: (error: string) => void;
}

export function useWebSocket({ conversationId, onToken, onComplete, onError }: UseWebSocketOptions) {
  const wsRef = useRef<WebSocket | null>(null);
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    if (!conversationId) return;

    const token = localStorage.getItem("access_token") || "";
    const orgId = localStorage.getItem("organization_id") || "";
    const userId = ""; // Would extract from JWT

    const ws = new WebSocket(
      `${WS_URL}/ws/tutor/${conversationId}?token=${token}&org_id=${orgId}&user_id=${userId}`
    );

    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === "token") {
          onToken?.(data.content);
        } else if (data.type === "complete") {
          onComplete?.(data);
        } else if (data.type === "error") {
          onError?.(data.content);
        }
      } catch {
        // Ignore parse errors
      }
    };

    wsRef.current = ws;

    return () => {
      ws.close();
    };
  }, [conversationId, onToken, onComplete, onError]);

  const sendMessage = useCallback(
    (content: string, lessonId?: string) => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(
          JSON.stringify({ type: "message", content, lesson_id: lessonId })
        );
      }
    },
    []
  );

  return { connected, sendMessage };
}
