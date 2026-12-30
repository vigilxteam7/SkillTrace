"""Guided onboarding routes for students.

Flow: welcome -> profile -> interests -> (assessment -> results -> roadmap) -> dashboard.
Steps 4-6 are optional and can be skipped. Progress is saved on the student
profile after every step, so leaving midway resumes at the same step. Mentors are
never sent into student onboarding.
"""
from __future__ import annotations

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from flask_login import current_user

from backend.controllers import assess_controller, onboarding_controller
from backend.services.competency_map import CATEGORY_BY_CODE, ONBOARDING_DOMAINS

bp = Blueprint("onboarding", __name__, url_prefix="/onboarding")


def _guard():
    """Return a redirect response when the visitor may not use onboarding."""
    if not current_user.is_authenticated:
        return redirect(url_for("auth.login", next=request.path))
    if current_user.role != "student":
        return redirect(url_for("mentor_portal.home"))
    return None


def _done_redirect():
    return redirect(url_for("dashboard.home"))


@bp.get("")
def start():
    blocked = _guard()
    if blocked:
        return blocked
    step = onboarding_controller.current_step(current_user)
    if step == "done":
        return _done_redirect()
    return redirect(url_for(onboarding_controller.STEP_ENDPOINTS[step]))


# ---------------------------------------------------------------------------
# Step 1 - welcome animation
# ---------------------------------------------------------------------------
@bp.route("/welcome", methods=("GET", "POST"))
def welcome():
    blocked = _guard()
    if blocked:
        return blocked
    step = onboarding_controller.current_step(current_user)
    if step == "done":
        return _done_redirect()

    if request.method == "POST":
        onboarding_controller.set_step(current_user, "profile")
        return redirect(url_for("onboarding.profile"))

    # The animation plays once per session (and only while the student is
    # actually on the welcome step). Returning users skip it.
    animate = step == "welcome" and not session.get("welcome_seen")
    session["welcome_seen"] = True
    return render_template(
        "pages/onboarding/welcome.html",
        animate=animate,
        next_url=url_for("onboarding.profile"),
    )


# ---------------------------------------------------------------------------
# Step 2 - profile
# ---------------------------------------------------------------------------
@bp.route("/profile", methods=("GET", "POST"))
def profile():
    blocked = _guard()
    if blocked:
        return blocked
    step = onboarding_controller.current_step(current_user)
    if step == "done":
        return _done_redirect()

    if request.method == "POST":
        ok, message = onboarding_controller.complete_profile(current_user, request.form)
        flash(message, "success" if ok else "error")
        if ok:
            return redirect(url_for("onboarding.interests"))
        return redirect(url_for("onboarding.profile"))

    return render_template(
        "pages/onboarding/profile.html",
        profile=current_user.student_profile,
    )


# ---------------------------------------------------------------------------
# Step 3 - interest discovery
# ---------------------------------------------------------------------------
@bp.route("/interests", methods=("GET", "POST"))
def interests():
    blocked = _guard()
    if blocked:
        return blocked
    step = onboarding_controller.current_step(current_user)
    if step == "done":
        return _done_redirect()
    if onboarding_controller.step_index(current_user) < onboarding_controller.STEP_ORDER.index("interests"):
        return redirect(url_for("onboarding.profile"))

    if request.method == "POST":
        ok, message = onboarding_controller.save_interests(
            current_user,
            request.form.getlist("domains"),
            request.form.get("goal_summary") or "",
        )
        flash(message, "success" if ok else "error")
        if ok:
            return redirect(url_for("onboarding.assessment"))
        return redirect(url_for("onboarding.interests"))

    return render_template(
        "pages/onboarding/interests.html",
        domains=ONBOARDING_DOMAINS,
        selected=onboarding_controller.domains_for_user(current_user),
        profile=current_user.student_profile,
    )


# ---------------------------------------------------------------------------
# Step 4 - optional adaptive assessment
# ---------------------------------------------------------------------------
@bp.get("/assessment")
def assessment():
    blocked = _guard()
    if blocked:
        return blocked
    step = onboarding_controller.current_step(current_user)
    if step == "done":
        return _done_redirect()
    if not onboarding_controller.required_complete(current_user):
        return redirect(url_for("onboarding.start"))
    return render_template("pages/onboarding/assessment.html", **onboarding_controller.assessment_context(current_user))


@bp.post("/assessment/start")
def assessment_start():
    blocked = _guard()
    if blocked:
        return blocked
    if not onboarding_controller.required_complete(current_user):
        return redirect(url_for("onboarding.start"))
    category = request.form.get("category") or ""
    if category not in CATEGORY_BY_CODE:
        abort(400)
    session_obj = assess_controller.start(
        current_user, category, request.form.get("self_rating") or "comfortable"
    )
    onboarding_controller.set_step(current_user, "assessment")
    return redirect(url_for("assess.session_view", session_id=session_obj.id))


@bp.post("/assessment/skip")
def assessment_skip():
    blocked = _guard()
    if blocked:
        return blocked
    if onboarding_controller.current_step(current_user) == "done":
        return _done_redirect()
    if not onboarding_controller.required_complete(current_user):
        return redirect(url_for("onboarding.start"))
    onboarding_controller.set_step(current_user, "results")
    return redirect(url_for("onboarding.results"))


# ---------------------------------------------------------------------------
# Step 5 - results
# ---------------------------------------------------------------------------
@bp.get("/results")
def results():
    blocked = _guard()
    if blocked:
        return blocked
    step = onboarding_controller.current_step(current_user)
    if step == "done":
        return _done_redirect()
    if not onboarding_controller.required_complete(current_user):
        return redirect(url_for("onboarding.start"))
    return render_template("pages/onboarding/results.html", **onboarding_controller.results_context(current_user))


@bp.post("/results/continue")
def results_continue():
    blocked = _guard()
    if blocked:
        return blocked
    if onboarding_controller.current_step(current_user) == "done":
        return _done_redirect()
    if not onboarding_controller.required_complete(current_user):
        return redirect(url_for("onboarding.start"))
    onboarding_controller.set_step(current_user, "roadmap")
    return redirect(url_for("onboarding.roadmap"))


# ---------------------------------------------------------------------------
# Step 6 - personalised roadmap
# ---------------------------------------------------------------------------
@bp.get("/roadmap")
def roadmap():
    blocked = _guard()
    if blocked:
        return blocked
    step = onboarding_controller.current_step(current_user)
    if step == "done":
        return _done_redirect()
    if not onboarding_controller.required_complete(current_user):
        return redirect(url_for("onboarding.start"))
    return render_template("pages/onboarding/roadmap.html", **onboarding_controller.roadmap_context(current_user))


@bp.post("/finish")
def finish():
    blocked = _guard()
    if blocked:
        return blocked
    if onboarding_controller.current_step(current_user) == "done":
        return _done_redirect()
    ok, message = onboarding_controller.finish(current_user)
    flash(message, "success" if ok else "error")
    if not ok:
        return redirect(url_for("onboarding.start"))
    return redirect(url_for("dashboard.home"))
