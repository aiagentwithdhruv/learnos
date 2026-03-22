-- LearnOS: All indexes for performance

-- Users
CREATE INDEX idx_users_org ON users(organization_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);

-- User profiles
CREATE INDEX idx_profiles_org ON user_profiles(organization_id);

-- Courses
CREATE INDEX idx_courses_org ON courses(organization_id);
CREATE INDEX idx_courses_instructor ON courses(instructor_id);
CREATE INDEX idx_courses_status ON courses(status);
CREATE INDEX idx_courses_category ON courses(category);
CREATE INDEX idx_courses_difficulty ON courses(difficulty);
CREATE INDEX idx_courses_created ON courses(created_at);

-- Course sections
CREATE INDEX idx_sections_course ON course_sections(course_id);
CREATE INDEX idx_sections_org ON course_sections(organization_id);

-- Lessons
CREATE INDEX idx_lessons_section ON lessons(section_id);
CREATE INDEX idx_lessons_course ON lessons(course_id);
CREATE INDEX idx_lessons_org ON lessons(organization_id);

-- Lesson content
CREATE INDEX idx_content_lesson ON lesson_content(lesson_id);
CREATE INDEX idx_content_course ON lesson_content(course_id);
CREATE INDEX idx_content_org ON lesson_content(organization_id);
CREATE INDEX idx_content_status ON lesson_content(status);

-- Vector index for RAG similarity search
CREATE INDEX idx_content_embedding ON lesson_content
    USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- Learning paths
CREATE INDEX idx_paths_org ON learning_paths(organization_id);
CREATE INDEX idx_paths_user ON learning_paths(user_id);
CREATE INDEX idx_paths_status ON learning_paths(status);
CREATE INDEX idx_path_nodes_path ON learning_path_nodes(path_id);

-- Enrollments
CREATE INDEX idx_enrollments_org ON enrollments(organization_id);
CREATE INDEX idx_enrollments_user ON enrollments(user_id);
CREATE INDEX idx_enrollments_course ON enrollments(course_id);
CREATE INDEX idx_enrollments_status ON enrollments(status);

-- Progress
CREATE INDEX idx_progress_user ON progress_records(user_id);
CREATE INDEX idx_progress_course ON progress_records(course_id);
CREATE INDEX idx_lesson_progress_user ON lesson_progress(user_id);
CREATE INDEX idx_lesson_progress_lesson ON lesson_progress(lesson_id);

-- Assessments
CREATE INDEX idx_assessments_org ON assessments(organization_id);
CREATE INDEX idx_assessments_course ON assessments(course_id);
CREATE INDEX idx_questions_assessment ON assessment_questions(assessment_id);
CREATE INDEX idx_submissions_assessment ON assessment_submissions(assessment_id);
CREATE INDEX idx_submissions_user ON assessment_submissions(user_id);
CREATE INDEX idx_answers_submission ON assessment_answers(submission_id);

-- Knowledge graph
CREATE INDEX idx_kg_nodes_org ON knowledge_graph_nodes(organization_id);
CREATE INDEX idx_kg_nodes_type ON knowledge_graph_nodes(type);
CREATE INDEX idx_kg_edges_source ON knowledge_graph_edges(source_node_id);
CREATE INDEX idx_kg_edges_target ON knowledge_graph_edges(target_node_id);

-- Recommendations
CREATE INDEX idx_recs_user ON recommendations(user_id);
CREATE INDEX idx_recs_score ON recommendations(score DESC);
CREATE INDEX idx_rec_feedback_user ON recommendation_feedback(user_id);

-- Video events
CREATE INDEX idx_video_events_lesson ON video_events(lesson_id);
CREATE INDEX idx_video_events_user ON video_events(user_id);
CREATE INDEX idx_video_events_created ON video_events(created_at);

-- AI tutor
CREATE INDEX idx_tutor_convs_user ON ai_tutor_conversations(user_id);
CREATE INDEX idx_tutor_convs_course ON ai_tutor_conversations(course_id);
CREATE INDEX idx_tutor_msgs_conv ON ai_tutor_messages(conversation_id);
CREATE INDEX idx_ai_logs_org ON ai_decision_logs(organization_id);
CREATE INDEX idx_ai_logs_agent ON ai_decision_logs(agent_type);

-- Notifications
CREATE INDEX idx_notifications_user ON notifications(user_id);
CREATE INDEX idx_notifications_read ON notifications(is_read);
CREATE INDEX idx_notifications_created ON notifications(created_at);

-- Audit logs
CREATE INDEX idx_audit_org ON audit_logs(organization_id);
CREATE INDEX idx_audit_actor ON audit_logs(actor_id);
CREATE INDEX idx_audit_resource ON audit_logs(resource_type);
CREATE INDEX idx_audit_created ON audit_logs(created_at);

-- Streaks
CREATE INDEX idx_streaks_org ON streaks(organization_id);

-- Certificates
CREATE INDEX idx_certs_user ON certificates(user_id);
CREATE INDEX idx_certs_course ON certificates(course_id);

-- Create the match function for vector similarity search
CREATE OR REPLACE FUNCTION match_lesson_content(
    query_embedding vector(1536),
    match_count int DEFAULT 5,
    filter_org_id uuid DEFAULT NULL,
    filter_course_id uuid DEFAULT NULL,
    filter_lesson_id uuid DEFAULT NULL
)
RETURNS TABLE (
    id uuid,
    lesson_id uuid,
    course_id uuid,
    content text,
    metadata jsonb,
    similarity float
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        lc.id,
        lc.lesson_id,
        lc.course_id,
        lc.content,
        lc.metadata,
        1 - (lc.embedding <=> query_embedding) AS similarity
    FROM lesson_content lc
    WHERE lc.status = 'ready'
        AND lc.embedding IS NOT NULL
        AND (filter_org_id IS NULL OR lc.organization_id = filter_org_id)
        AND (filter_course_id IS NULL OR lc.course_id = filter_course_id)
        AND (filter_lesson_id IS NULL OR lc.lesson_id = filter_lesson_id)
    ORDER BY lc.embedding <=> query_embedding
    LIMIT match_count;
END;
$$;
