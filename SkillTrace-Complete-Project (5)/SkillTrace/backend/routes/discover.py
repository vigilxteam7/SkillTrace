"""Exploration-first experience."""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from backend.controllers import discover_controller
from backend.services.competency_map import INTEREST_OPTIONS

bp = Blueprint("discover", __name__)


@bp.get("/discover")
@login_required
def index():
    profile = current_user.student_profile
    return render_template(
        "pages/discover/index.html",
        interest_options=INTEREST_OPTIONS,
        selected=profile.interest_list if profile else [],
        last=current_user.activities[:3],
    )


@bp.post("/discover/suggest")
@login_required
def suggest():
    interests = request.form.getlist("interests")
    if not interests:
        flash("Pick at least one interest so there is something to work with.", "error")
        return redirect(url_for("discover.index"))

    result = discover_controller.submit_exploration(
        current_user,
        interests=interests,
        activities_text=(request.form.get("activities") or "").strip(),
        energising=(request.form.get("energising") or "").strip(),
    )
    starters = discover_controller.starter_challenges(result["suggestions"])
    return render_template(
        "pages/discover/result.html",
        result=result,
        starters=starters,
    )
