-- LearnOS: Engagement tables — video events, discussions, gamification, streaks

CREATE TABLE video_events (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid NOT NULL REFERENCES users(id),
    lesson_id uuid NOT NULL REFERENCES lessons(id),
    event_type video_event_type NOT NULL,
    position_seconds float NOT NULL,
    duration_seconds float,
    playback_speed float DEFAULT 1.0,
    metadata jsonb DEFAULT '{}',
    created_at timestamptz DEFAULT now()
);

CREATE TABLE discussions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    course_id uuid NOT NULL REFERENCES courses(id),
    lesson_id uuid REFERENCES lessons(id),
    user_id uuid NOT NULL REFERENCES users(id),
    title text NOT NULL,
    content text NOT NULL,
    is_pinned boolean DEFAULT false,
    is_resolved boolean DEFAULT false,
    upvote_count int DEFAULT 0,
    reply_count int DEFAULT 0,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

CREATE TABLE discussion_replies (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    discussion_id uuid NOT NULL REFERENCES discussions(id) ON DELETE CASCADE,
    user_id uuid NOT NULL REFERENCES users(id),
    content text NOT NULL,
    is_best_answer boolean DEFAULT false,
    is_ai_generated boolean DEFAULT false,
    upvote_count int DEFAULT 0,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

CREATE TABLE gamification_points (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid NOT NULL REFERENCES users(id),
    points int NOT NULL,
    reason text NOT NULL,
    source_type text,
    source_id uuid,
    created_at timestamptz DEFAULT now()
);

CREATE TABLE badges (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid REFERENCES tenants(id),
    name text NOT NULL,
    description text NOT NULL,
    icon_url text,
    criteria jsonb NOT NULL,
    created_at timestamptz DEFAULT now()
);

CREATE TABLE user_badges (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid NOT NULL REFERENCES users(id),
    badge_id uuid NOT NULL REFERENCES badges(id),
    earned_at timestamptz DEFAULT now(),
    UNIQUE (user_id, badge_id)
);

CREATE TABLE streaks (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid NOT NULL UNIQUE REFERENCES users(id),
    current_streak int DEFAULT 0,
    longest_streak int DEFAULT 0,
    last_activity_date date,
    streak_protected boolean DEFAULT false,
    updated_at timestamptz DEFAULT now()
);
