-- LearnOS: Support tables — certificates, notifications, audit logs, API keys

CREATE TABLE certificates (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid NOT NULL REFERENCES users(id),
    course_id uuid REFERENCES courses(id),
    path_id uuid REFERENCES learning_paths(id),
    verification_code text NOT NULL UNIQUE,
    title text NOT NULL,
    status certificate_status DEFAULT 'issued',
    pdf_url text,
    issued_at timestamptz NOT NULL,
    expires_at timestamptz,
    created_at timestamptz DEFAULT now()
);

CREATE TABLE notifications (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid NOT NULL REFERENCES users(id),
    type notification_type NOT NULL,
    title text NOT NULL,
    message text NOT NULL,
    data jsonb DEFAULT '{}',
    is_read boolean DEFAULT false,
    read_at timestamptz,
    created_at timestamptz DEFAULT now()
);

CREATE TABLE audit_logs (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    actor_id uuid REFERENCES users(id),
    action text NOT NULL,
    resource_type text NOT NULL,
    resource_id uuid,
    details jsonb DEFAULT '{}',
    ip_address text,
    created_at timestamptz DEFAULT now()
);

CREATE TABLE api_keys (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    name text NOT NULL,
    key_hash text NOT NULL,
    scopes jsonb DEFAULT '["read"]',
    expires_at timestamptz,
    last_used_at timestamptz,
    created_at timestamptz DEFAULT now()
);
