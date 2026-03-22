-- LearnOS: Knowledge graph tables

CREATE TABLE knowledge_graph_nodes (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    name text NOT NULL,
    description text,
    type knowledge_node_type NOT NULL,
    difficulty difficulty_level,
    course_id uuid REFERENCES courses(id),
    lesson_id uuid REFERENCES lessons(id),
    metadata jsonb DEFAULT '{}',
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now(),
    UNIQUE (organization_id, name)
);

CREATE TABLE knowledge_graph_edges (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id uuid NOT NULL REFERENCES tenants(id),
    source_node_id uuid NOT NULL REFERENCES knowledge_graph_nodes(id) ON DELETE CASCADE,
    target_node_id uuid NOT NULL REFERENCES knowledge_graph_nodes(id) ON DELETE CASCADE,
    edge_type edge_type NOT NULL,
    weight float DEFAULT 1.0,
    created_at timestamptz DEFAULT now(),
    UNIQUE (source_node_id, target_node_id, edge_type)
);

-- Add FK from learning_path_nodes and assessment_questions
ALTER TABLE learning_path_nodes ADD CONSTRAINT fk_lpn_knowledge_node
    FOREIGN KEY (knowledge_node_id) REFERENCES knowledge_graph_nodes(id);

ALTER TABLE assessment_questions ADD CONSTRAINT fk_aq_knowledge_node
    FOREIGN KEY (knowledge_node_id) REFERENCES knowledge_graph_nodes(id);
