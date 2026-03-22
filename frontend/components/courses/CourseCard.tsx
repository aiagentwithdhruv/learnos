import Link from "next/link";
import { Badge } from "@/components/ui/Badge";
import { Card } from "@/components/ui/Card";
import { BookOpen, Clock, Star, Users } from "lucide-react";
import type { Course } from "@/types";
import { formatDuration, truncate } from "@/lib/utils";

interface CourseCardProps {
  course: Course;
  showEnrollButton?: boolean;
}

export function CourseCard({ course, showEnrollButton = true }: CourseCardProps) {
  const difficultyVariant = {
    beginner: "success" as const,
    intermediate: "brand" as const,
    advanced: "warning" as const,
    expert: "error" as const,
  };

  return (
    <Card className="hover:border-brand/30 transition-colors duration-150">
      {course.thumbnail_url && (
        <div className="aspect-video bg-gray-100 rounded-lg mb-4 overflow-hidden">
          <img src={course.thumbnail_url} alt={course.title} className="w-full h-full object-cover" />
        </div>
      )}
      {!course.thumbnail_url && (
        <div className="aspect-video bg-gradient-to-br from-brand/10 to-brand/5 rounded-lg mb-4 flex items-center justify-center">
          <BookOpen className="w-10 h-10 text-brand/40" />
        </div>
      )}

      <div className="space-y-3">
        <div className="flex items-center gap-2">
          <Badge variant={difficultyVariant[course.difficulty as keyof typeof difficultyVariant] || "default"}>
            {course.difficulty}
          </Badge>
          {course.category && <Badge>{course.category}</Badge>}
        </div>

        <Link href={`/courses/${course.id}`}>
          <h3 className="text-base font-semibold text-text-primary hover:text-brand transition-colors line-clamp-2">
            {course.title}
          </h3>
        </Link>

        {course.description && (
          <p className="text-sm text-text-muted line-clamp-2">{truncate(course.description, 120)}</p>
        )}

        <div className="flex items-center gap-4 text-xs text-text-muted">
          {course.estimated_hours && (
            <span className="flex items-center gap-1">
              <Clock className="w-3.5 h-3.5" />
              {formatDuration(course.estimated_hours * 60)}
            </span>
          )}
          <span className="flex items-center gap-1">
            <Users className="w-3.5 h-3.5" />
            {course.enrollment_count}
          </span>
          {course.rating_avg > 0 && (
            <span className="flex items-center gap-1">
              <Star className="w-3.5 h-3.5 fill-warning text-warning" />
              {course.rating_avg.toFixed(1)}
            </span>
          )}
        </div>

        {showEnrollButton && (
          <Link
            href={`/courses/${course.id}`}
            className="btn-primary block text-center text-sm mt-2"
          >
            View Course
          </Link>
        )}
      </div>
    </Card>
  );
}
