"""Small, additive schema upgrades for existing databases.

The project uses ``db.create_all()`` on start-up, which creates *new* tables but
never adds a column to a table that already exists. When a release adds an
optional column, this module adds it in place (SQLite and PostgreSQL) without
touching existing rows, so no user data is lost or overwritten.

The same statements are kept in ``database/migrations/`` for teams that prefer
to run SQL by hand (see ``002_onboarding_and_roadmap.sql``).
"""
from __future__ import annotations

from sqlalchemy import inspect, text

from backend.extensions import db

# Table -> list of (column name, portable SQL column definition).
ADDITIVE_COLUMNS: dict[str, list[tuple[str, str]]] = {
    "student_profiles": [
        ("course", "VARCHAR(140)"),
        ("academic_year", "VARCHAR(40)"),
        ("onboarding_step", "VARCHAR(24)"),
        ("onboarding_completed_at", "TIMESTAMP"),
    ],
    "roadmap_items": [
        ("is_optional", "BOOLEAN DEFAULT FALSE"),
        ("estimated_minutes", "INTEGER"),
    ],
}


def _dialect_name() -> str:
    return db.session.get_bind().dialect.name


def ensure_schema() -> dict:
    """Add any missing columns and mark legacy accounts as onboarded.

    Returns a short summary for the start-up log.
    """
    summary = {"added": [], "legacy_marked": 0}
    inspector = inspect(db.engine)
    existing_tables = set(inspector.get_table_names())

    for table, columns in ADDITIVE_COLUMNS.items():
        if table not in existing_tables:
            continue
        present = {c["name"] for c in inspector.get_columns(table)}
        for name, definition in columns:
            if name in present:
                continue
            db.session.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {definition}"))
            summary["added"].append(f"{table}.{name}")
    db.session.commit()

    # Accounts created before onboarding existed already used the dashboard.
    # They must not be forced through onboarding again. New accounts always set
    # onboarding_step explicitly in auth_controller.create_account().
    if "student_profiles" in existing_tables:
        result = db.session.execute(
            text(
                "UPDATE student_profiles SET onboarded = :done, onboarding_step = 'done' "
                "WHERE onboarding_step IS NULL AND (onboarded IS NULL OR onboarded = :not_done)"
            ),
            {"done": True, "not_done": False},
        )
        summary["legacy_marked"] = result.rowcount or 0
        db.session.commit()

    return summary
