-- LearnOS: Learning path tables

CREATE TABLE learning_paths (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid REFERENCES users(id),
    title text NOT NULL,
    description text,
    goal text,
    is_ai_generated boolean DEFAULT false,
    is_template boolean DEFAULT false,
    estimated_hours float,
    status progress_status DEFAULT 'not_started',
    completed_at timestamptz,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

CREATE TABLE learning_path_nodes (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    path_id uuid NOT NULL REFERENCES learning_paths(id) ON DELETE CASCADE,
    course_id uuid REFERENCES courses(id),
    lesson_id uuid REFERENCES lessons(id),
    assessment_id uuid,
    knowledge_node_id uuid,
    order_index int NOT NULL,
    is_milestone boolean DEFAULT false,
    status progress_status DEFAULT 'not_started',
    completed_at timestamptz,
    created_at timestamptz DEFAULT now(),
    UNIQUE (path_id, order_index)
);
