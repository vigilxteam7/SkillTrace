"""Registration, sign-in and sign-out routes."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_user, logout_user

from backend.controllers import auth_controller
from backend.extensions import db
from backend.models import User
from backend.services.competency_map import DIMENSIONS, INTEREST_OPTIONS
from backend.services import activity_service

bp = Blueprint("auth", __name__)


def _demo_accounts() -> list[dict]:
    # Students first so reviewers land in the learner experience, plus mentors.
    students = User.query.filter_by(is_demo=True, role="student").order_by(User.id).limit(4).all()
    mentors = User.query.filter_by(is_demo=True, role="mentor").order_by(User.id).limit(2).all()
    users = students + mentors
    return [{"name": u.name, "email": u.email, "role": u.role, "headline": u.headline} for u in users]


@bp.route("/register", methods=("GET", "POST"))
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.home"))

    form_values = request.form.to_dict(flat=False) if request.method == "POST" else {}
    errors: dict[str, str] = {}

    if request.method == "POST":
        errors = auth_controller.validate_registration(request.form)
        if not errors:
            user = auth_controller.create_account(request.form)
            login_user(user)
            session.permanent = True
            flash(f"Welcome to SkillTrace, {user.first_name}. Let’s set up your profile.", "success")
            if user.role == "student":
                return redirect(url_for("onboarding.start"))
            return redirect(url_for("mentor_portal.home"))
        flash("Please fix the highlighted fields.", "error")

    return render_template(
        "pages/auth/register.html",
        errors=errors,
        values=form_values,
        dimensions=DIMENSIONS,
        interest_options=INTEREST_OPTIONS,
    )


@bp.route("/login", methods=("GET", "POST"))
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.home"))

    email = ""
    if request.method == "POST":
        email = (request.form.get("email") or "").strip()
        user, error = auth_controller.authenticate(email, request.form.get("password") or "")
        if error:
            flash(error, "error")
        else:
            login_user(user, remember=bool(request.form.get("remember")))
            session.permanent = True
            activity_service.log(user.id, "account", "Signed in")
            from backend.controllers import onboarding_controller

            if user.role == "mentor":
                target = url_for("mentor_portal.home")
            elif onboarding_controller.is_complete(user):
                target = url_for("dashboard.home")
            else:
                target = url_for("onboarding.start")
            next_url = request.args.get("next")
            return redirect(next_url if next_url and next_url.startswith("/") else target)

    return render_template("pages/auth/login.html", email=email, demo_accounts=_demo_accounts())


@bp.route("/logout", methods=("POST",))
def logout():
    if current_user.is_authenticated:
        activity_service.log(current_user.id, "account", "Signed out")
    logout_user()
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("dashboard.landing"))
