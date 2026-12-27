"""Evidence submission and follow-up verification."""
from __future__ import annotations

from backend.extensions import db
from backend.models import Evidence, utcnow
from backend.services import activity_service, evaluation_service, profile_service
from backend.services.competency_map import DIMENSION_CODES
from backend.services.upload_service import UploadError, save_upload


def list_evidence(user) -> list[Evidence]:
    return (
        Evidence.query.filter_by(user_id=user.id)
        .order_by(Evidence.created_at.desc())
        .all()
    )


def create_evidence(user, form, file_storage, app_config) -> tuple[Evidence | None, str | None]:
    title = (form.get("title") or "").strip()
    description = (form.get("description") or "").strip()
    contribution = (form.get("contribution") or "").strip()
    url = (form.get("url") or "").strip()
    dimension = form.get("dimension") or ""

    if len(title) < 4:
        return None, "Give the evidence a descriptive title."
    if dimension not in DIMENSION_CODES:
        return None, "Choose which skill dimension this evidence belongs to."
    if len(description) < 15:
        return None, "Describe what the work is in at least a sentence."
    if len(contribution.split()) < 15 and not file_storage.filename and not url:
        return None, "Describe your own contribution, or attach a file / link so it can be reviewed."

    original_name = stored_name = None
    if file_storage and getattr(file_storage, "filename", ""):
        try:
            original_name, stored_name = save_upload(
                file_storage,
                app_config["UPLOAD_FOLDER"],
                app_config["ALLOWED_UPLOAD_EXTENSIONS"],
                app_config["MAX_CONTENT_LENGTH"],
            )
        except UploadError as error:
            return None, str(error)

    if not stored_name and not url:
        return None, "Attach a file or add a project link — otherwise there is nothing to verify."

    evidence = Evidence(
        user_id=user.id,
        title=title,
        item_type=form.get("item_type") or "project",
        dimension=dimension,
        competency=(form.get("competency") or "").strip() or None,
        url=url or None,
        description=description,
        contribution=contribution,
        tools_used=(form.get("tools_used") or "").strip() or None,
        file_name=original_name,
        file_stored_name=stored_name,
        verification_status="pending",
    )
    db.session.add(evidence)
    db.session.commit()

    activity_service.log(user.id, "evidence", f"Submitted evidence: {title}")
    return evidence, None


def verify(evidence: Evidence, form) -> dict:
    """Score the follow-up answers and update the evidence record."""
    answers = []
    for item in evaluation_service.VERIFICATION_QUESTIONS:
        answers.append(
            {"key": item["key"], "answer": (form.get(f"answer_{item['key']}") or "").strip()}
        )

    outcome = evaluation_service.verify_evidence(evidence.contribution or "", answers)
    evidence.verification_answers = answers
    evidence.verification_score = outcome["score"]
    evidence.verification_status = outcome["status"]
    evidence.reviewer_note = outcome["note"]
    if outcome["status"] == "verified":
        evidence.verified_at = utcnow()
    db.session.commit()

    # Signals: verified evidence counts strongly, partial counts weakly.
    if outcome["status"] in ("verified", "partial"):
        weight = 0.7 if outcome["status"] == "verified" else 0.35
        confidence = 0.9 if outcome["status"] == "verified" else 0.45
        profile_service.add_signal(
            user_id=evidence.user_id,
            dimension=evidence.dimension,
            competency=evidence.competency or evidence.title,
            source="evidence",
            source_id=evidence.id,
            strength=weight * outcome["score"] + (0.1 if outcome["status"] == "verified" else 0),
            confidence=confidence,
            note=f"{evidence.status_label}: {evidence.title}",
        )

    activity_service.log(
        evidence.user_id, "evidence",
        f"Evidence “{evidence.title}” — {evidence.status_label.lower()}",
    )
    return outcome
