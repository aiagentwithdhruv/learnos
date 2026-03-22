-- LearnOS: Core tables — tenants, users, user_profiles

CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "vector";

CREATE TABLE tenants (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name text NOT NULL,
    slug text NOT NULL UNIQUE,
    domain text,
    settings jsonb DEFAULT '{}',
    plan text DEFAULT 'starter',
    max_learners int DEFAULT 100,
    max_storage_gb int DEFAULT 50,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

CREATE TABLE users (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    auth_id uuid NOT NULL UNIQUE,
    email text NOT NULL,
    display_name text NOT NULL,
    avatar_url text,
    role user_role NOT NULL,
    is_active boolean DEFAULT true,
    metadata jsonb DEFAULT '{}',
    last_login_at timestamptz,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

CREATE TABLE user_profiles (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    user_id uuid NOT NULL UNIQUE REFERENCES users(id),
    goals jsonb DEFAULT '[]',
    experience_level difficulty_level,
    role_title text,
    interests jsonb DEFAULT '[]',
    preferred_learning_style text,
    daily_time_budget_minutes int DEFAULT 30,
    onboarding_completed boolean DEFAULT false,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);
