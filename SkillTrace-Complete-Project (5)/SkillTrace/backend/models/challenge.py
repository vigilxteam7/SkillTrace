"""Practical challenges and their rule-based rubric evaluations."""
from backend.extensions import db
from backend.models import utcnow


class Challenge(db.Model):
    """A practical task with a transparent, published rubric.

    rubric is a list of criteria:
        {"criterion": "...", "weight": 30, "min_words": 40,
         "keywords": ["tradeoff", "because"], "hint": "..."}
    The evaluator in backend/services/evaluation_service.py scores each criterion
    with deterministic keyword/structure checks - no hidden AI model is used.
    """

    __tablename__ = "challenges"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(80), unique=True, nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(60), nullable=False)
    dimension = db.Column(db.String(40), nullable=False)
    difficulty = db.Column(db.Integer, default=2, nullable=False)
    summary = db.Column(db.Text)
    instructions = db.Column(db.Text, nullable=False)
    submission_type = db.Column(db.String(30), default="text")  # text | text_or_file
    estimated_minutes = db.Column(db.Integer, default=20)
    rubric = db.Column(db.JSON, default=list)
    competency = db.Column(db.String(120))
    next_activity = db.Column(db.String(220))
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    submissions = db.relationship("ChallengeSubmission", back_populates="challenge")

    @property
    def rubric_list(self) -> list[dict]:
        return list(self.rubric or [])

    @property
    def total_weight(self) -> int:
        return sum(int(c.get("weight", 0)) for c in self.rubric_list) or 1


class ChallengeSubmission(db.Model):
    __tablename__ = "challenge_submissions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    challenge_id = db.Column(db.Integer, db.ForeignKey("challenges.id"), nullable=False)
    content = db.Column(db.Text, nullable=False)
    file_name = db.Column(db.String(200))
    file_stored_name = db.Column(db.String(200))
    score = db.Column(db.Float, default=0.0)          # 0 - 100
    rubric_result = db.Column(db.JSON, default=list)  # per-criterion outcome
    feedback = db.Column(db.Text)
    strengths = db.Column(db.JSON, default=list)
    improvements = db.Column(db.JSON, default=list)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    user = db.relationship("User", back_populates="submissions")
    challenge = db.relationship("Challenge", back_populates="submissions")
