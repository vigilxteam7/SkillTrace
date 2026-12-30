"""Blueprint registration - one module per feature area."""
from flask import Flask


def register_blueprints(app: Flask) -> None:
    from backend.routes import (
        assess,
        auth,
        challenges,
        collaborators,
        dashboard,
        discover,
        evidence,
        mentor_portal,
        mentors,
        onboarding,
        opportunities,
        profile,
        roadmap,
        seo,
        settings,
    )

    for module in (
        auth, dashboard, discover, assess, challenges, evidence,
        profile, roadmap, mentors, mentor_portal, opportunities,
        collaborators, settings, seo, onboarding,
    ):
        app.register_blueprint(module.bp)
