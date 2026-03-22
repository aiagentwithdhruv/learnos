export interface User {
  id: string;
  organization_id: string;
  email: string;
  display_name: string;
  avatar_url?: string;
  role: "admin" | "instructor" | "student";
  is_active: boolean;
  created_at: string;
}

export interface Course {
  id: string;
  organization_id: string;
  instructor_id: string;
  title: string;
  slug: string;
  description?: string;
  thumbnail_url?: string;
  category?: string;
  tags: string[];
  difficulty: string;
  status: string;
  estimated_hours?: number;
  rating_avg: number;
  rating_count: number;
  enrollment_count: number;
  published_at?: string;
  created_at: string;
}

export interface Section {
  id: string;
  course_id: string;
  title: string;
  description?: string;
  order_index: number;
  lessons?: Lesson[];
}

export interface Lesson {
  id: string;
  section_id: string;
  course_id: string;
  title: string;
  type: string;
  content_url?: string;
  content_text?: string;
  duration_minutes?: number;
  order_index: number;
  is_free_preview: boolean;
}

export interface Enrollment {
  id: string;
  user_id: string;
  course_id: string;
  status: string;
  progress_percentage: number;
  enrolled_at: string;
}

export interface LearningPath {
  id: string;
  title: string;
  description?: string;
  goal?: string;
  is_ai_generated: boolean;
  estimated_hours?: number;
  status: string;
  nodes: LearningPathNode[];
}

export interface LearningPathNode {
  id: string;
  path_id: string;
  course_id?: string;
  order_index: number;
  is_milestone: boolean;
  status: string;
}

export interface Assessment {
  id: string;
  course_id: string;
  title: string;
  description?: string;
  type: string;
  time_limit_minutes?: number;
  passing_score: number;
}

export interface Conversation {
  id: string;
  lesson_id?: string;
  course_id?: string;
  title?: string;
  message_count: number;
  created_at: string;
}

export interface TutorMessage {
  id: string;
  conversation_id: string;
  sender_type: "student" | "ai" | "system";
  content: string;
  citations: Citation[];
  confidence?: number;
  created_at: string;
}

export interface Citation {
  chunk_id: string;
  source: string;
  snippet: string;
}

export interface Notification {
  id: string;
  type: string;
  title: string;
  message: string;
  is_read: boolean;
  created_at: string;
}

export interface StreakData {
  current_streak: number;
  longest_streak: number;
  last_activity_date?: string;
}

export interface Recommendation {
  course_id: string;
  score: number;
  reason?: string;
  course?: Course;
}

export interface ApiResponse<T> {
  data: T;
  message: string;
}

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  message: string;
}
