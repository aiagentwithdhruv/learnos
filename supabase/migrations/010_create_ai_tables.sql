-- LearnOS: AI tables — tutor conversations, messages, decision logs

CREATE TABLE ai_tutor_conversations (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid NOT NULL REFERENCES users(id),
    course_id uuid REFERENCES courses(id),
    lesson_id uuid REFERENCES lessons(id),
    title text,
    message_count int DEFAULT 0,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

CREATE TABLE ai_tutor_messages (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    conversation_id uuid NOT NULL REFERENCES ai_tutor_conversations(id) ON DELETE CASCADE,
    sender_type sender_type NOT NULL,
    content text NOT NULL,
    citations jsonb DEFAULT '[]',
    confidence float,
    tokens_used int,
    cost_usd float,
    created_at timestamptz DEFAULT now()
);

CREATE TABLE ai_decision_logs (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid REFERENCES users(id),
    agent_type text NOT NULL,
    model text NOT NULL,
    input_tokens int,
    output_tokens int,
    decision jsonb NOT NULL,
    confidence float,
    cost_usd float,
    latency_ms int,
    success boolean DEFAULT true,
    error text,
    created_at timestamptz DEFAULT now()
);
