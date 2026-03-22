-- LearnOS: Assessment tables

CREATE TABLE assessments (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    course_id uuid NOT NULL REFERENCES courses(id),
    section_id uuid REFERENCES course_sections(id),
    title text NOT NULL,
    description text,
    type assessment_type NOT NULL,
    time_limit_minutes int,
    passing_score float DEFAULT 70.0,
    max_attempts int DEFAULT 3,
    randomize_questions boolean DEFAULT true,
    show_explanations boolean DEFAULT true,
    is_adaptive boolean DEFAULT false,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

CREATE TABLE assessment_questions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    assessment_id uuid NOT NULL REFERENCES assessments(id) ON DELETE CASCADE,
    type question_type NOT NULL,
    content text NOT NULL,
    options jsonb,
    correct_answer jsonb NOT NULL,
    explanation text,
    points float DEFAULT 1.0,
    difficulty difficulty_level NOT NULL,
    grading_rubric text,
    knowledge_node_id uuid,
    order_index int NOT NULL,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

CREATE TABLE assessment_submissions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    assessment_id uuid NOT NULL REFERENCES assessments(id),
    user_id uuid NOT NULL REFERENCES users(id),
    attempt_number int NOT NULL,
    score float,
    total_points float,
    earned_points float,
    passed boolean,
    time_taken_minutes float,
    started_at timestamptz NOT NULL,
    submitted_at timestamptz,
    graded_at timestamptz,
    created_at timestamptz DEFAULT now(),
    UNIQUE (assessment_id, user_id, attempt_number)
);

CREATE TABLE assessment_answers (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    submission_id uuid NOT NULL REFERENCES assessment_submissions(id) ON DELETE CASCADE,
    question_id uuid NOT NULL REFERENCES assessment_questions(id),
    answer jsonb NOT NULL,
    is_correct boolean,
    points_earned float DEFAULT 0.0,
    ai_feedback text,
    created_at timestamptz DEFAULT now()
);
