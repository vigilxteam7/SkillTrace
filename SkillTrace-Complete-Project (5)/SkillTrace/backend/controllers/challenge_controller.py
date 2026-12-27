"""Practical challenge listing, submission and rule-based scoring."""
from __future__ import annotations

from backend.extensions import db
from backend.models import Challenge, ChallengeSubmission
from backend.services import activity_service, evaluation_service, profile_service, roadmap_service
from backend.services.upload_service import UploadError, save_upload


def list_challenges(user, category: str | None = None, difficulty: int | None = None) -> list[dict]:
    query = Challenge.query.filter_by(is_active=True)
    if category:
        query = query.filter_by(category=category)
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    challenges = query.order_by(Challenge.category, Challenge.difficulty).all()

    my_subs = {
        s.challenge_id: s
        for s in ChallengeSubmission.query.filter_by(user_id=user.id)
        .order_by(ChallengeSubmission.created_at)
        .all()
    }
    return [{"challenge": c, "submission": my_subs.get(c.id)} for c in challenges]


def submit(user, challenge: Challenge, form, file_storage, app_config) -> tuple[dict, str | None]:
    """Evaluate and record a submission. Returns (result, error_message)."""
    content = (form.get("content") or "").strip()
    if len(content.split()) < 10:
        return {}, "Please write at least a few sentences — the rubric needs something to read."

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
            return {}, str(error)

    has_link = bool((form.get("link") or "").strip())
    result = evaluation_service.evaluate_challenge(
        challenge, content, has_file=bool(stored_name), has_link=has_link
    )

    submission = ChallengeSubmission(
        user_id=user.id,
        challenge_id=challenge.id,
        content=content,
        file_name=original_name,
        file_stored_name=stored_name,
        score=result["score"],
        rubric_result=result["criteria"],
        feedback=result["feedback"],
        strengths=result["strengths"],
        improvements=result["improvements"],
    )
    db.session.add(submission)
    db.session.commit()

    # Turn the attempt into a skill signal (confidence scales with the score).
    profile_service.add_signal(
        user_id=user.id,
        dimension=challenge.dimension,
        competency=challenge.competency or challenge.title,
        source="challenge",
        source_id=submission.id,
        strength=result["score"] / 100,
        confidence=0.65 if result["score"] >= 60 else 0.45,
        note=f"Rubric {result['score']:.0f}/100 on “{challenge.title}”",
    )

    # Any roadmap step pointing at this challenge can be marked as done.
    for item in user.roadmap_items:
        if item.challenge_id == challenge.id and item.status != "completed":
            item.status = "completed"
    db.session.commit()
    roadmap_service.sync_roadmap(user)

    activity_service.log(
        user.id, "challenge",
        f"Completed “{challenge.title}” with {result['score']:.0f}/100",
    )
    return {"result": result, "submission": submission}, None
