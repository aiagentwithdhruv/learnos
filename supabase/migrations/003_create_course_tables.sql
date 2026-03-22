-- LearnOS: Course tables — courses, sections, lessons, lesson_content

CREATE TABLE courses (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    instructor_id uuid NOT NULL REFERENCES users(id),
    title text NOT NULL,
    slug text NOT NULL,
    description text,
    thumbnail_url text,
    category text,
    tags jsonb DEFAULT '[]',
    difficulty difficulty_level NOT NULL,
    status course_status DEFAULT 'draft',
    estimated_hours float,
    prerequisites jsonb DEFAULT '[]',
    version int DEFAULT 1,
    rating_avg float DEFAULT 0.0,
    rating_count int DEFAULT 0,
    enrollment_count int DEFAULT 0,
    published_at timestamptz,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now(),
    deleted_at timestamptz,
    UNIQUE (organization_id, slug)
);

CREATE TABLE course_sections (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    course_id uuid NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    title text NOT NULL,
    description text,
    order_index int NOT NULL,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now(),
    UNIQUE (course_id, order_index)
);

CREATE TABLE lessons (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    section_id uuid NOT NULL REFERENCES course_sections(id) ON DELETE CASCADE,
    course_id uuid NOT NULL REFERENCES courses(id),
    title text NOT NULL,
    type lesson_type NOT NULL,
    content_url text,
    content_text text,
    duration_minutes int,
    order_index int NOT NULL,
    is_free_preview boolean DEFAULT false,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now(),
    UNIQUE (section_id, order_index)
);

CREATE TABLE lesson_content (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    lesson_id uuid NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
    course_id uuid NOT NULL REFERENCES courses(id),
    content text NOT NULL,
    embedding vector(1536),
    chunk_index int NOT NULL,
    metadata jsonb DEFAULT '{}',
    status document_status DEFAULT 'pending',
    created_at timestamptz DEFAULT now()
);
