"""Opportunity discovery, matching explanation and a saved shortlist."""
from __future__ import annotations

from backend.extensions import db
from backend.models import Opportunity, OpportunitySave
from backend.services import activity_service, matching_service
from backend.services.competency_map import DIMENSION_BY_CODE


def overview(user, opp_type: str | None = None, saved_only: bool = False) -> dict:
    matches = matching_service.recommend_opportunities(user, limit=50)
    if opp_type:
        matches = [m for m in matches if m["opportunity"].opp_type == opp_type]

    saves = {s.opportunity_id: s for s in OpportunitySave.query.filter_by(user_id=user.id)}
    if saved_only:
        matches = [m for m in matches if m["opportunity"].id in saves]

    types = sorted({o.opp_type for o in Opportunity.query.all()})
    return {
        "matches": matches,
        "saves": saves,
        "types": types,
        "selected_type": opp_type,
        "saved_only": saved_only,
        "total": Opportunity.query.count(),
    }


def toggle_save(user, opportunity_id: int, note: str = "") -> tuple[bool, str]:
    opportunity = db.session.get(Opportunity, opportunity_id)
    if not opportunity:
        return False, "Opportunity not found."
    existing = OpportunitySave.query.filter_by(
        user_id=user.id, opportunity_id=opportunity.id
    ).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
        return True, "Removed from your shortlist."
    db.session.add(OpportunitySave(user_id=user.id, opportunity_id=opportunity.id, note=(note or "")[:300]))
    db.session.commit()
    activity_service.log(user.id, "opportunity", f"Shortlisted: {opportunity.title}")
    return True, "Added to your shortlist."
