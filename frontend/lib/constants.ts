export const APP_NAME = "LearnOS";
export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";
export const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000/api/v1";

export const ROLES = {
  ADMIN: "admin",
  INSTRUCTOR: "instructor",
  STUDENT: "student",
} as const;

export const DIFFICULTY_LEVELS = ["beginner", "intermediate", "advanced", "expert"] as const;

export const COURSE_STATUSES = ["draft", "review", "published", "archived"] as const;

export const PROGRESS_STATUSES = ["not_started", "in_progress", "completed"] as const;
