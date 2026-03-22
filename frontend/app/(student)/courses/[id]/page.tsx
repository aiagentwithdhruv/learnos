"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { BookOpen, Clock, Star, Users, ChevronDown } from "lucide-react";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { apiGet, apiPost } from "@/lib/api";
import { formatDuration } from "@/lib/utils";
import type { Course, Section } from "@/types";

export default function CourseDetailPage() {
  const params = useParams();
  const router = useRouter();
  const [course, setCourse] = useState<Course | null>(null);
  const [sections, setSections] = useState<Section[]>([]);
  const [enrolling, setEnrolling] = useState(false);
  const [enrolled, setEnrolled] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchCourse = async () => {
      try {
        const [courseRes, curriculumRes] = await Promise.all([
          apiGet<{ data: Course }>(`/courses/${params.id}`),
          apiGet<{ data: { sections: Section[] } }>(`/courses/${params.id}/curriculum`),
        ]);
        setCourse(courseRes.data);
        setSections(curriculumRes.data.sections || []);
      } catch {
        // Handle error
      } finally {
        setLoading(false);
      }
    };
    fetchCourse();
  }, [params.id]);

  const handleEnroll = async () => {
    setEnrolling(true);
    try {
      await apiPost(`/courses/${params.id}/enroll`, {});
      setEnrolled(true);
      router.push(`/courses/${params.id}/learn`);
    } catch {
      // Handle error
    } finally {
      setEnrolling(false);
    }
  };

  if (loading) {
    return <div className="animate-pulse space-y-4"><div className="h-8 bg-gray-200 rounded w-1/2" /><div className="h-64 bg-gray-200 rounded-card" /></div>;
  }

  if (!course) {
    return <div className="card text-center py-12"><p className="text-text-muted">Course not found</p></div>;
  }

  return (
    <div className="max-w-4xl space-y-6">
      {/* Header */}
      <div>
        <div className="flex gap-2 mb-3">
          <Badge variant="brand">{course.difficulty}</Badge>
          {course.category && <Badge>{course.category}</Badge>}
        </div>
        <h1 className="page-title">{course.title}</h1>
        {course.description && <p className="text-text-muted mt-2">{course.description}</p>}

        <div className="flex items-center gap-6 mt-4 text-sm text-text-muted">
          {course.estimated_hours && (
            <span className="flex items-center gap-1"><Clock className="w-4 h-4" />{formatDuration(course.estimated_hours * 60)}</span>
          )}
          <span className="flex items-center gap-1"><Users className="w-4 h-4" />{course.enrollment_count} enrolled</span>
          {course.rating_avg > 0 && (
            <span className="flex items-center gap-1"><Star className="w-4 h-4 fill-warning text-warning" />{course.rating_avg.toFixed(1)} ({course.rating_count})</span>
          )}
        </div>
      </div>

      {/* Enroll Button */}
      <Button onClick={handleEnroll} loading={enrolling} disabled={enrolled} size="lg">
        {enrolled ? "Enrolled — Go to Course" : "Enroll Now"}
      </Button>

      {/* Curriculum */}
      <Card>
        <h2 className="section-header mb-4">Curriculum</h2>
        {sections.length === 0 ? (
          <p className="text-text-muted text-sm">No curriculum available yet.</p>
        ) : (
          <div className="space-y-3">
            {sections.map((section) => (
              <details key={section.id} className="group border border-border rounded-lg">
                <summary className="flex items-center justify-between px-4 py-3 cursor-pointer">
                  <span className="font-medium text-sm">{section.title}</span>
                  <ChevronDown className="w-4 h-4 text-text-muted group-open:rotate-180 transition-transform" />
                </summary>
                <div className="px-4 pb-3 space-y-2">
                  {(section.lessons || []).map((lesson) => (
                    <div key={lesson.id} className="flex items-center gap-3 text-sm text-text-muted">
                      <BookOpen className="w-4 h-4" />
                      <span>{lesson.title}</span>
                      {lesson.duration_minutes && (
                        <span className="ml-auto text-xs">{lesson.duration_minutes}m</span>
                      )}
                    </div>
                  ))}
                </div>
              </details>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
