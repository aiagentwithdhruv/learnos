-- LearnOS: Create all custom enum types
CREATE TYPE course_status AS ENUM ('draft', 'review', 'published', 'archived');
CREATE TYPE lesson_type AS ENUM ('video', 'text', 'pdf', 'slides', 'code', 'interactive');
CREATE TYPE content_type AS ENUM ('markdown', 'html', 'url', 'file');
CREATE TYPE enrollment_status AS ENUM ('active', 'completed', 'dropped', 'suspended');
CREATE TYPE progress_status AS ENUM ('not_started', 'in_progress', 'completed');
CREATE TYPE assessment_type AS ENUM ('quiz', 'exam', 'pre_assessment', 'practice');
CREATE TYPE question_type AS ENUM ('mcq', 'multi_select', 'true_false', 'short_answer', 'coding', 'essay');
CREATE TYPE difficulty_level AS ENUM ('beginner', 'intermediate', 'advanced', 'expert');
CREATE TYPE knowledge_node_type AS ENUM ('concept', 'skill', 'topic', 'prerequisite');
CREATE TYPE certificate_status AS ENUM ('issued', 'expired', 'revoked');
CREATE TYPE notification_type AS ENUM ('system', 'achievement', 'deadline', 'recommendation', 'instructor', 'enrollment', 'assessment');
CREATE TYPE user_role AS ENUM ('admin', 'instructor', 'student', 'org_manager');
CREATE TYPE sender_type AS ENUM ('student', 'ai', 'system');
CREATE TYPE document_status AS ENUM ('pending', 'processing', 'ready', 'failed');
CREATE TYPE edge_type AS ENUM ('prerequisite', 'related', 'builds_on');
CREATE TYPE feedback_type AS ENUM ('thumbs_up', 'thumbs_down', 'skip', 'enroll');
CREATE TYPE video_event_type AS ENUM ('play', 'pause', 'seek', 'speed_change', 'segment_watched', 'buffer', 'complete');
