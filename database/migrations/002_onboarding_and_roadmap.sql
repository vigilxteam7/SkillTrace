-- ---------------------------------------------------------------------------
-- SkillTrace migration 002: guided onboarding + interactive roadmap
-- ---------------------------------------------------------------------------
-- Additive only: no table is dropped and no existing value is deleted.
-- The app applies the same changes automatically on start-up
-- (backend/services/schema_service.py), so running this file by hand is only
-- needed if you manage the database yourself.
--
-- Works on PostgreSQL and SQLite. On PostgreSQL, skip a line that says the
-- column already exists (IF NOT EXISTS support differs between versions).
-- ---------------------------------------------------------------------------

-- Student profile: course and academic year for onboarding, plus saved
-- onboarding progress. Existing students are treated as already onboarded.
ALTER TABLE student_profiles ADD COLUMN course VARCHAR(140);
ALTER TABLE student_profiles ADD COLUMN academic_year VARCHAR(40);
ALTER TABLE student_profiles ADD COLUMN onboarding_step VARCHAR(24);
ALTER TABLE student_profiles ADD COLUMN onboarding_completed_at TIMESTAMP;

UPDATE student_profiles
   SET onboarded = TRUE, onboarding_step = 'done'
 WHERE onboarding_step IS NULL
   AND (onboarded IS NULL OR onboarded = FALSE);

-- Roadmap items: optional activities and estimated effort for the learning path.
ALTER TABLE roadmap_items ADD COLUMN is_optional BOOLEAN DEFAULT FALSE;
ALTER TABLE roadmap_items ADD COLUMN estimated_minutes INTEGER;
