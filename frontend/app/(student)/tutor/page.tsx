"use client";

import { useEffect, useState } from "react";
import { MessageSquare, Plus } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { TutorChat } from "@/components/tutor/TutorChat";
import { useTutor } from "@/hooks/useTutor";
import { formatDate } from "@/lib/utils";
import type { TutorMessage } from "@/types";

export default function TutorPage() {
  const { conversations, messages, loading, fetchConversations, createConversation, sendMessage, fetchMessages } = useTutor();
  const [activeConvId, setActiveConvId] = useState<string | null>(null);
  const [chatMessages, setChatMessages] = useState<TutorMessage[]>([]);
  const [sending, setSending] = useState(false);

  useEffect(() => {
    fetchConversations();
  }, [fetchConversations]);

  const handleSelectConversation = async (convId: string) => {
    setActiveConvId(convId);
    await fetchMessages(convId);
  };

  useEffect(() => {
    setChatMessages(messages);
  }, [messages]);

  const handleNewConversation = async () => {
    const conv = await createConversation();
    setActiveConvId(conv.id);
    setChatMessages([]);
    fetchConversations();
  };

  const handleSend = async (content: string) => {
    if (!activeConvId) return;
    setSending(true);
    try {
      const userMsg: TutorMessage = {
        id: Date.now().toString(),
        conversation_id: activeConvId,
        sender_type: "student",
        content,
        citations: [],
        created_at: new Date().toISOString(),
      };
      setChatMessages((prev) => [...prev, userMsg]);

      const result = await sendMessage(activeConvId, content);
      const aiMsg: TutorMessage = {
        id: (Date.now() + 1).toString(),
        conversation_id: activeConvId,
        sender_type: "ai",
        content: result.content,
        citations: result.citations as any[],
        created_at: new Date().toISOString(),
      };
      setChatMessages((prev) => [...prev, aiMsg]);
    } catch {
      // Handle error
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="flex gap-6 h-[calc(100vh-8rem)]">
      {/* Conversation list */}
      <div className="w-80 flex-shrink-0 flex flex-col">
        <div className="flex items-center justify-between mb-4">
          <h1 className="section-header">AI Tutor</h1>
          <Button onClick={handleNewConversation} size="sm">
            <Plus className="w-4 h-4 mr-1" /> New Chat
          </Button>
        </div>

        <Card className="flex-1 overflow-y-auto p-2 space-y-1">
          {conversations.length === 0 ? (
            <div className="py-8 text-center text-text-muted text-sm">
              <MessageSquare className="w-8 h-8 mx-auto mb-2 text-brand/30" />
              No conversations yet
            </div>
          ) : (
            conversations.map((conv) => (
              <button
                key={conv.id}
                onClick={() => handleSelectConversation(conv.id)}
                className={`w-full text-left px-3 py-2.5 rounded-lg text-sm transition-colors ${
                  activeConvId === conv.id ? "bg-brand/10 text-brand" : "text-text-muted hover:bg-gray-50"
                }`}
              >
                <p className="font-medium truncate">{conv.title || "New Conversation"}</p>
                <p className="text-xs mt-0.5">{formatDate(conv.created_at)} · {conv.message_count} messages</p>
              </button>
            ))
          )}
        </Card>
      </div>

      {/* Chat */}
      <div className="flex-1">
        {activeConvId ? (
          <TutorChat messages={chatMessages} onSendMessage={handleSend} loading={sending} />
        ) : (
          <Card className="h-full flex items-center justify-center">
            <div className="text-center text-text-muted">
              <MessageSquare className="w-12 h-12 mx-auto mb-3 text-brand/20" />
              <p>Select a conversation or start a new one</p>
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}
