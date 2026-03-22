"use client";

import { useState } from "react";
import { Search } from "lucide-react";
import { CourseCard } from "@/components/courses/CourseCard";
import { useCourses } from "@/hooks/useCourses";
import { DIFFICULTY_LEVELS } from "@/lib/constants";

export default function CourseCatalog() {
  const [search, setSearch] = useState("");
  const [difficulty, setDifficulty] = useState("");
  const { courses, total, loading, error } = useCourses({ search, difficulty: difficulty || undefined });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="page-title">Course Catalog</h1>
        <p className="text-text-muted mt-1">{total} courses available</p>
      </div>

      {/* Filters */}
      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
          <input
            type="text"
            placeholder="Search courses..."
            className="input-field pl-10"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <select
          className="input-field w-auto"
          value={difficulty}
          onChange={(e) => setDifficulty(e.target.value)}
        >
          <option value="">All Levels</option>
          {DIFFICULTY_LEVELS.map((d) => (
            <option key={d} value={d}>{d.charAt(0).toUpperCase() + d.slice(1)}</option>
          ))}
        </select>
      </div>

      {/* Course Grid */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div key={i} className="card animate-pulse">
              <div className="aspect-video bg-gray-200 rounded-lg mb-4" />
              <div className="h-4 bg-gray-200 rounded w-3/4 mb-2" />
              <div className="h-3 bg-gray-200 rounded w-1/2" />
            </div>
          ))}
        </div>
      ) : error ? (
        <div className="card text-center py-12">
          <p className="text-error">{error}</p>
        </div>
      ) : courses.length === 0 ? (
        <div className="card text-center py-12">
          <p className="text-text-muted">No courses found. Try a different search.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {courses.map((course) => (
            <CourseCard key={course.id} course={course} />
          ))}
        </div>
      )}
    </div>
  );
}
