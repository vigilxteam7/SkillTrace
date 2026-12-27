"""The evidence-based skill profile."""
from flask import Blueprint, render_template
from flask_login import current_user

from backend.controllers import profile_controller
from backend.security import student_required

bp = Blueprint("profile", __name__, url_prefix="/profile")


@bp.get("")
@student_required
def index():
    return render_template("pages/profile/index.html", **profile_controller.profile_view(current_user))
