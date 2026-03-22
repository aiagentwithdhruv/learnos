-- LearnOS: Enrollment and progress tables

CREATE TABLE enrollments (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid NOT NULL REFERENCES users(id),
    course_id uuid NOT NULL REFERENCES courses(id),
    status enrollment_status DEFAULT 'active',
    progress_percentage float DEFAULT 0.0,
    enrolled_at timestamptz DEFAULT now(),
    completed_at timestamptz,
    last_accessed_at timestamptz,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now(),
    UNIQUE (user_id, course_id)
);

CREATE TABLE progress_records (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid NOT NULL REFERENCES users(id),
    course_id uuid NOT NULL REFERENCES courses(id),
    lessons_completed int DEFAULT 0,
    lessons_total int DEFAULT 0,
    time_spent_minutes int DEFAULT 0,
    last_lesson_id uuid REFERENCES lessons(id),
    status progress_status DEFAULT 'not_started',
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now(),
    UNIQUE (user_id, course_id)
);

CREATE TABLE lesson_progress (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid NOT NULL REFERENCES users(id),
    lesson_id uuid NOT NULL REFERENCES lessons(id),
    course_id uuid NOT NULL REFERENCES courses(id),
    status progress_status DEFAULT 'not_started',
    percentage_complete float DEFAULT 0.0,
    time_spent_minutes int DEFAULT 0,
    completed_at timestamptz,
    last_position_seconds int DEFAULT 0,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now(),
    UNIQUE (user_id, lesson_id)
);
