"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { CheckCircle, Play } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { TutorChat } from "@/components/tutor/TutorChat";
import { Button } from "@/components/ui/Button";
import { apiGet, apiPost } from "@/lib/api";
import { cn } from "@/lib/utils";
import type { Lesson, Section, TutorMessage } from "@/types";

export default function LearnPage() {
  const params = useParams();
  const [sections, setSections] = useState<Section[]>([]);
  const [currentLesson, setCurrentLesson] = useState<Lesson | null>(null);
  const [messages, setMessages] = useState<TutorMessage[]>([]);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [tutorLoading, setTutorLoading] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await apiGet<{ data: { sections: Section[] } }>(`/courses/${params.id}/curriculum`);
        const allSections = res.data.sections || [];
        setSections(allSections);
        // Auto-select first lesson
        const firstLesson = allSections[0]?.lessons?.[0];
        if (firstLesson) setCurrentLesson(firstLesson);
      } catch {
        // Handle error
      } finally {
        setLoading(false);
      }
    };
    fetch();
  }, [params.id]);

  const handleSendMessage = async (content: string) => {
    if (!conversationId && currentLesson) {
      // Create conversation
      const res = await apiPost<{ data: { id: string } }>("/tutor/conversations", {
        lesson_id: currentLesson.id,
        course_id: params.id,
      });
      setConversationId(res.data.id);
    }

    setTutorLoading(true);
    try {
      const userMsg: TutorMessage = {
        id: Date.now().toString(),
        conversation_id: conversationId || "",
        sender_type: "student",
        content,
        citations: [],
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, userMsg]);

      const res = await apiPost<{ data: { content: string; citations: unknown[] } }>("/tutor/completions", {
        conversation_id: conversationId,
        content,
        lesson_id: currentLesson?.id,
      });

      const aiMsg: TutorMessage = {
        id: (Date.now() + 1).toString(),
        conversation_id: conversationId || "",
        sender_type: "ai",
        content: res.data.content,
        citations: res.data.citations as any[],
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, aiMsg]);
    } catch {
      // Handle error
    } finally {
      setTutorLoading(false);
    }
  };

  const handleMarkComplete = async () => {
    if (!currentLesson) return;
    await apiPost(`/progress/lessons/${currentLesson.id}/complete`, {});
  };

  if (loading) {
    return <div className="animate-pulse h-96 bg-gray-200 rounded-card" />;
  }

  return (
    <div className="flex gap-6 h-[calc(100vh-8rem)]">
      {/* Sidebar - Lesson list */}
      <div className="w-72 flex-shrink-0 overflow-y-auto">
        <Card className="p-3">
          {sections.map((section) => (
            <div key={section.id} className="mb-4">
              <p className="text-xs font-semibold text-text-muted uppercase tracking-wide px-2 mb-2">
                {section.title}
              </p>
              {(section.lessons || []).map((lesson) => (
                <button
                  key={lesson.id}
                  onClick={() => setCurrentLesson(lesson)}
                  className={cn(
                    "w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm text-left transition-colors",
                    currentLesson?.id === lesson.id
                      ? "bg-brand/10 text-brand font-medium"
                      : "text-text-muted hover:bg-gray-50"
                  )}
                >
                  <Play className="w-3.5 h-3.5 flex-shrink-0" />
                  <span className="truncate">{lesson.title}</span>
                </button>
              ))}
            </div>
          ))}
        </Card>
      </div>

      {/* Main content */}
      <div className="flex-1 flex flex-col gap-4 min-w-0">
        {currentLesson ? (
          <>
            <Card className="flex-shrink-0">
              <div className="flex items-center justify-between mb-4">
                <h2 className="section-header">{currentLesson.title}</h2>
                <Button onClick={handleMarkComplete} variant="secondary" size="sm">
                  <CheckCircle className="w-4 h-4 mr-1" /> Mark Complete
                </Button>
              </div>

              {currentLesson.type === "video" && currentLesson.content_url ? (
                <div className="aspect-video bg-black rounded-lg flex items-center justify-center">
                  <p className="text-white text-sm">Video Player: {currentLesson.content_url}</p>
                </div>
              ) : currentLesson.content_text ? (
                <div className="prose prose-sm max-w-none text-text-primary">
                  {currentLesson.content_text}
                </div>
              ) : (
                <div className="aspect-video bg-gray-50 rounded-lg flex items-center justify-center">
                  <p className="text-text-muted text-sm">No content available</p>
                </div>
              )}
            </Card>
          </>
        ) : (
          <Card className="flex-1 flex items-center justify-center">
            <p className="text-text-muted">Select a lesson to begin</p>
          </Card>
        )}
      </div>

      {/* AI Tutor */}
      <div className="w-96 flex-shrink-0">
        <TutorChat
          messages={messages}
          onSendMessage={handleSendMessage}
          loading={tutorLoading}
        />
      </div>
    </div>
  );
}
