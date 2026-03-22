-- LearnOS: Recommendation tables

CREATE TABLE recommendations (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid NOT NULL REFERENCES users(id),
    course_id uuid NOT NULL REFERENCES courses(id),
    score float NOT NULL,
    reason text,
    algorithm text NOT NULL,
    rank int NOT NULL,
    is_dismissed boolean DEFAULT false,
    computed_at timestamptz NOT NULL,
    created_at timestamptz DEFAULT now()
);

CREATE TABLE recommendation_feedback (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid NOT NULL REFERENCES users(id),
    recommendation_id uuid NOT NULL REFERENCES recommendations(id),
    course_id uuid NOT NULL REFERENCES courses(id),
    feedback feedback_type NOT NULL,
    created_at timestamptz DEFAULT now()
);
