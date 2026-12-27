"""Complementary collaborator matching with mutual consent."""
from __future__ import annotations

from backend.extensions import db
from backend.models import CollaborationRequest, User, utcnow
from backend.services import activity_service, matching_service


def overview(user) -> dict:
    suggestions = matching_service.recommend_collaborators(user, limit=6)
    incoming = (
        CollaborationRequest.query.filter_by(recipient_id=user.id)
        .order_by(CollaborationRequest.created_at.desc())
        .all()
    )
    outgoing = (
        CollaborationRequest.query.filter_by(requester_id=user.id)
        .order_by(CollaborationRequest.created_at.desc())
        .all()
    )
    connected_ids = {
        r.requester_id for r in incoming
    } | {r.recipient_id for r in outgoing}
    suggestions = [s for s in suggestions if s["student"].id not in connected_ids]
    return {"suggestions": suggestions, "incoming": incoming, "outgoing": outgoing}


def send_request(user, recipient_id: int, message: str, project_idea: str) -> tuple[bool, str]:
    recipient = db.session.get(User, recipient_id)
    if not recipient or recipient.role != "student" or recipient.id == user.id:
        return False, "That student could not be found."
    if CollaborationRequest.query.filter(
        db.or_(
            db.and_(CollaborationRequest.requester_id == user.id,
                    CollaborationRequest.recipient_id == recipient.id),
            db.and_(CollaborationRequest.requester_id == recipient.id,
                    CollaborationRequest.recipient_id == user.id),
        )
    ).first():
        return False, "There is already a collaboration request between you two."
    if len((message or "").split()) < 10:
        return False, "Add a short message explaining what you would like to work on."

    match = next(
        (s for s in matching_service.recommend_collaborators(user, limit=25)
         if s["student"].id == recipient.id),
        None,
    )
    request = CollaborationRequest(
        requester_id=user.id,
        recipient_id=recipient.id,
        project_idea=(project_idea or "").strip()[:200] or None,
        message=message.strip(),
        complement_note=" ".join(match["reasons"]) if match else None,
        status="pending",
    )
    db.session.add(request)
    db.session.commit()
    activity_service.log(user.id, "collaboration", f"Sent a collaboration request to {recipient.name}")
    activity_service.log(recipient.id, "collaboration", f"New collaboration request from {user.name}")
    return True, "Request sent. Collaboration only starts if they accept."


def respond(user, request_id: int, decision: str) -> tuple[bool, str]:
    request = db.session.get(CollaborationRequest, request_id)
    if not request or request.recipient_id != user.id:
        return False, "Request not found."
    if request.status != "pending":
        return False, "That request has already been answered."
    if decision not in ("accepted", "declined"):
        return False, "Choose accept or decline."
    request.status = decision
    request.responded_at = utcnow()
    db.session.commit()
    activity_service.log(user.id, "collaboration", f"{decision.title()} a collaboration request")
    activity_service.log(request.requester_id, "collaboration",
                         f"{user.name} {decision} your collaboration request")
    return True, f"Collaboration request {decision}."
