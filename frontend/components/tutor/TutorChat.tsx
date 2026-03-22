"use client";

import { useState, useRef, useEffect } from "react";
import { Send, Bot, User } from "lucide-react";
import { Button } from "@/components/ui/Button";
import { cn } from "@/lib/utils";
import type { TutorMessage } from "@/types";

interface TutorChatProps {
  messages: TutorMessage[];
  onSendMessage: (content: string) => void;
  loading?: boolean;
  streamingContent?: string;
}

export function TutorChat({ messages, onSendMessage, loading, streamingContent }: TutorChatProps) {
  const [input, setInput] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, streamingContent]);

  const handleSend = () => {
    if (!input.trim() || loading) return;
    onSendMessage(input.trim());
    setInput("");
  };

  return (
    <div className="flex flex-col h-full bg-surface border border-border rounded-card">
      {/* Header */}
      <div className="px-4 py-3 border-b border-border flex items-center gap-2">
        <Bot className="w-5 h-5 text-brand" />
        <span className="font-semibold text-sm text-text-primary">AI Tutor</span>
        <span className="text-xs text-text-muted">Powered by GPT-4o</span>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && !streamingContent && (
          <div className="text-center py-12 text-text-muted">
            <Bot className="w-12 h-12 mx-auto mb-3 text-brand/30" />
            <p className="text-sm">Ask me anything about this lesson.</p>
            <p className="text-xs mt-1">I will guide you using the Socratic method.</p>
          </div>
        )}

        {messages.map((msg) => (
          <div
            key={msg.id}
            className={cn(
              "flex gap-3",
              msg.sender_type === "student" ? "justify-end" : "justify-start"
            )}
          >
            {msg.sender_type !== "student" && (
              <div className="w-8 h-8 rounded-full bg-brand/10 flex items-center justify-center flex-shrink-0">
                <Bot className="w-4 h-4 text-brand" />
              </div>
            )}
            <div
              className={cn(
                "max-w-[80%] rounded-xl px-4 py-3 text-sm",
                msg.sender_type === "student"
                  ? "bg-brand text-white"
                  : "bg-gray-50 text-text-primary"
              )}
            >
              <p className="whitespace-pre-wrap">{msg.content}</p>
              {msg.citations && msg.citations.length > 0 && (
                <div className="mt-2 pt-2 border-t border-gray-200">
                  <p className="text-xs text-text-muted font-medium mb-1">Sources:</p>
                  {msg.citations.map((c, i) => (
                    <p key={i} className="text-xs text-text-muted">
                      [{i + 1}] {c.source}
                    </p>
                  ))}
                </div>
              )}
            </div>
            {msg.sender_type === "student" && (
              <div className="w-8 h-8 rounded-full bg-brand flex items-center justify-center flex-shrink-0">
                <User className="w-4 h-4 text-white" />
              </div>
            )}
          </div>
        ))}

        {streamingContent && (
          <div className="flex gap-3">
            <div className="w-8 h-8 rounded-full bg-brand/10 flex items-center justify-center flex-shrink-0">
              <Bot className="w-4 h-4 text-brand" />
            </div>
            <div className="max-w-[80%] rounded-xl px-4 py-3 text-sm bg-gray-50 text-text-primary">
              <p className="whitespace-pre-wrap">{streamingContent}</p>
              <span className="inline-block w-2 h-4 bg-brand/50 animate-pulse" />
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="p-4 border-t border-border">
        <div className="flex gap-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && handleSend()}
            placeholder="Ask a question..."
            className="input-field flex-1"
            disabled={loading}
          />
          <Button onClick={handleSend} loading={loading} size="md">
            <Send className="w-4 h-4" />
          </Button>
        </div>
      </div>
    </div>
  );
}
