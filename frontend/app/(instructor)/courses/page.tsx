"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Plus, BookOpen } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { apiGet } from "@/lib/api";
import type { Course } from "@/types";

export default function InstructorCoursesPage() {
  const [courses, setCourses] = useState<Course[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiGet<{ data: Course[] }>("/courses")
      .then((res) => setCourses(res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="animate-pulse h-48 bg-gray-200 rounded-card" />;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="page-title">My Courses</h1>
        <Link href="/instructor/courses/new">
          <Button><Plus className="w-4 h-4 mr-2" /> New Course</Button>
        </Link>
      </div>

      {courses.length === 0 ? (
        <Card className="text-center py-12">
          <BookOpen className="w-12 h-12 mx-auto mb-3 text-brand/30" />
          <p className="text-text-muted">No courses yet. Create your first course.</p>
        </Card>
      ) : (
        <div className="space-y-3">
          {courses.map((course) => (
            <Card key={course.id} className="hover:border-brand/30 transition-colors">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-semibold text-text-primary">{course.title}</h3>
                  <div className="flex gap-2 mt-2">
                    <Badge variant={course.status === "published" ? "success" : "default"}>{course.status}</Badge>
                    <Badge variant="brand">{course.difficulty}</Badge>
                    <span className="text-xs text-text-muted">{course.enrollment_count} enrolled</span>
                  </div>
                </div>
                <div className="flex gap-2">
                  <Link href={`/instructor/courses/${course.id}/edit`}><Button variant="secondary" size="sm">Edit</Button></Link>
                  <Link href={`/instructor/courses/${course.id}/students`}><Button variant="tertiary" size="sm">Students</Button></Link>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
