-- SkillTrace database schema (generated from the SQLAlchemy models in backend/models/)
-- Engine: SQLite locally / PostgreSQL in production. Run `python -m backend.seed --reset` to seed.
-- This file is a readable reference; the app creates these tables itself via db.create_all().

CREATE TABLE users (
    id INTEGER NOT NULL, 
    name VARCHAR(120) NOT NULL, 
    email VARCHAR(190) NOT NULL, 
    password_hash VARCHAR(255) NOT NULL, 
    role VARCHAR(16) NOT NULL, 
    headline VARCHAR(160), 
    location VARCHAR(120), 
    avatar_colour VARCHAR(16), 
    is_demo BOOLEAN NOT NULL, 
    created_at DATETIME NOT NULL, 
    last_login_at DATETIME, 
    PRIMARY KEY (id)
);

CREATE TABLE student_profiles (
    id INTEGER NOT NULL, 
    user_id INTEGER NOT NULL, 
    education_stage VARCHAR(80), 
    institution VARCHAR(140), 
    interests JSON, 
    goal_summary TEXT, 
    preferred_contact VARCHAR(40), 
    onboarded BOOLEAN NOT NULL, 
    created_at DATETIME NOT NULL, 
    updated_at DATETIME, 
    PRIMARY KEY (id), 
    UNIQUE (user_id), 
    FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE mentor_profiles (
    id INTEGER NOT NULL, 
    user_id INTEGER NOT NULL, 
    professional_role VARCHAR(140) NOT NULL, 
    organisation VARCHAR(140), 
    years_experience INTEGER, 
    expertise JSON, 
    can_guide JSON, 
    mentorship_areas JSON, 
    availability VARCHAR(140), 
    meeting_mode VARCHAR(60), 
    bio TEXT, 
    max_mentees INTEGER, 
    created_at DATETIME NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (user_id), 
    FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE questions (
    id INTEGER NOT NULL, 
    external_id VARCHAR(40), 
    category VARCHAR(60) NOT NULL, 
    dimension VARCHAR(40) NOT NULL, 
    competency VARCHAR(120) NOT NULL, 
    difficulty INTEGER NOT NULL, 
    qtype VARCHAR(32) NOT NULL, 
    prompt TEXT NOT NULL, 
    scenario TEXT, 
    options JSON, 
    correct_index INTEGER, 
    expected_keywords JSON, 
    min_keywords INTEGER, 
    explanation TEXT, 
    PRIMARY KEY (id)
);

CREATE TABLE assessment_sessions (
    id INTEGER NOT NULL, 
    user_id INTEGER NOT NULL, 
    category VARCHAR(60) NOT NULL, 
    difficulty INTEGER NOT NULL, 
    start_difficulty INTEGER NOT NULL, 
    status VARCHAR(20) NOT NULL, 
    served_ids JSON, 
    current_question_id INTEGER, 
    correct_count INTEGER, 
    question_count INTEGER, 
    result JSON, 
    started_at DATETIME NOT NULL, 
    completed_at DATETIME, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id), 
    FOREIGN KEY(current_question_id) REFERENCES questions (id)
);

CREATE TABLE assessment_responses (
    id INTEGER NOT NULL, 
    session_id INTEGER NOT NULL, 
    question_id INTEGER NOT NULL, 
    dimension VARCHAR(40) NOT NULL, 
    competency VARCHAR(120) NOT NULL, 
    difficulty INTEGER NOT NULL, 
    answer_index INTEGER, 
    answer_text TEXT, 
    awarded FLOAT, 
    is_correct BOOLEAN, 
    matched_keywords JSON, 
    feedback TEXT, 
    created_at DATETIME NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(session_id) REFERENCES assessment_sessions (id), 
    FOREIGN KEY(question_id) REFERENCES questions (id)
);

CREATE TABLE challenges (
    id INTEGER NOT NULL, 
    slug VARCHAR(80) NOT NULL, 
    title VARCHAR(160) NOT NULL, 
    category VARCHAR(60) NOT NULL, 
    dimension VARCHAR(40) NOT NULL, 
    difficulty INTEGER NOT NULL, 
    summary TEXT, 
    instructions TEXT NOT NULL, 
    submission_type VARCHAR(30), 
    estimated_minutes INTEGER, 
    rubric JSON, 
    competency VARCHAR(120), 
    next_activity VARCHAR(220), 
    is_active BOOLEAN NOT NULL, 
    created_at DATETIME NOT NULL, 
    PRIMARY KEY (id)
);

CREATE TABLE challenge_submissions (
    id INTEGER NOT NULL, 
    user_id INTEGER NOT NULL, 
    challenge_id INTEGER NOT NULL, 
    content TEXT NOT NULL, 
    file_name VARCHAR(200), 
    file_stored_name VARCHAR(200), 
    score FLOAT, 
    rubric_result JSON, 
    feedback TEXT, 
    strengths JSON, 
    improvements JSON, 
    created_at DATETIME NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id), 
    FOREIGN KEY(challenge_id) REFERENCES challenges (id)
);

CREATE TABLE evidence (
    id INTEGER NOT NULL, 
    user_id INTEGER NOT NULL, 
    title VARCHAR(160) NOT NULL, 
    item_type VARCHAR(30), 
    dimension VARCHAR(40), 
    competency VARCHAR(120), 
    url VARCHAR(400), 
    description TEXT, 
    contribution TEXT, 
    tools_used VARCHAR(300), 
    file_name VARCHAR(200), 
    file_stored_name VARCHAR(200), 
    verification_answers JSON, 
    verification_score FLOAT, 
    verification_status VARCHAR(24), 
    reviewer_note TEXT, 
    created_at DATETIME NOT NULL, 
    verified_at DATETIME, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE skill_signals (
    id INTEGER NOT NULL, 
    user_id INTEGER NOT NULL, 
    dimension VARCHAR(40) NOT NULL, 
    competency VARCHAR(120), 
    source VARCHAR(20) NOT NULL, 
    source_id INTEGER, 
    strength FLOAT NOT NULL, 
    confidence FLOAT NOT NULL, 
    is_evidence BOOLEAN NOT NULL, 
    note VARCHAR(300), 
    created_at DATETIME NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE discovery_responses (
    id INTEGER NOT NULL, 
    user_id INTEGER NOT NULL, 
    interests JSON, 
    enjoyed_activities TEXT, 
    energising_moment TEXT, 
    suggested_dimensions JSON, 
    suggested_categories JSON, 
    confidence_note VARCHAR(300), 
    created_at DATETIME NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE roadmap_items (
    id INTEGER NOT NULL, 
    user_id INTEGER NOT NULL, 
    title VARCHAR(180) NOT NULL, 
    kind VARCHAR(30), 
    reason TEXT NOT NULL, 
    dimension VARCHAR(40), 
    priority INTEGER, 
    status VARCHAR(20) NOT NULL, 
    link_url VARCHAR(400), 
    link_label VARCHAR(80), 
    challenge_id INTEGER, 
    created_at DATETIME NOT NULL, 
    updated_at DATETIME, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id), 
    FOREIGN KEY(challenge_id) REFERENCES challenges (id)
);

CREATE TABLE mentor_requests (
    id INTEGER NOT NULL, 
    student_id INTEGER NOT NULL, 
    mentor_id INTEGER NOT NULL, 
    focus_area VARCHAR(120), 
    message TEXT NOT NULL, 
    match_score INTEGER, 
    match_reason TEXT, 
    status VARCHAR(16) NOT NULL, 
    mentor_note TEXT, 
    created_at DATETIME NOT NULL, 
    responded_at DATETIME, 
    PRIMARY KEY (id), 
    FOREIGN KEY(student_id) REFERENCES users (id), 
    FOREIGN KEY(mentor_id) REFERENCES users (id)
);

CREATE TABLE opportunities (
    id INTEGER NOT NULL, 
    title VARCHAR(180) NOT NULL, 
    provider VARCHAR(160) NOT NULL, 
    opp_type VARCHAR(30) NOT NULL, 
    description TEXT, 
    skills JSON, 
    competency_tags JSON, 
    eligibility VARCHAR(300), 
    requirements TEXT, 
    location_mode VARCHAR(40), 
    deadline_text VARCHAR(80), 
    link VARCHAR(400), 
    link_label VARCHAR(120), 
    is_demonstration BOOLEAN NOT NULL, 
    created_at DATETIME NOT NULL, 
    PRIMARY KEY (id)
);

CREATE TABLE opportunity_saves (
    id INTEGER NOT NULL, 
    user_id INTEGER NOT NULL, 
    opportunity_id INTEGER NOT NULL, 
    note VARCHAR(300), 
    created_at DATETIME NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id), 
    FOREIGN KEY(opportunity_id) REFERENCES opportunities (id)
);

CREATE TABLE collaboration_requests (
    id INTEGER NOT NULL, 
    requester_id INTEGER NOT NULL, 
    recipient_id INTEGER NOT NULL, 
    project_idea VARCHAR(200), 
    message TEXT NOT NULL, 
    complement_note TEXT, 
    status VARCHAR(16) NOT NULL, 
    created_at DATETIME NOT NULL, 
    responded_at DATETIME, 
    PRIMARY KEY (id), 
    FOREIGN KEY(requester_id) REFERENCES users (id), 
    FOREIGN KEY(recipient_id) REFERENCES users (id)
);

CREATE TABLE activities (
    id INTEGER NOT NULL, 
    user_id INTEGER NOT NULL, 
    kind VARCHAR(30), 
    summary VARCHAR(240) NOT NULL, 
    detail VARCHAR(300), 
    created_at DATETIME NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(user_id) REFERENCES users (id)
);
