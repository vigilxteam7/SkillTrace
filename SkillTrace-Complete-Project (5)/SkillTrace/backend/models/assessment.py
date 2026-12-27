"""Question bank, assessment sessions and individual responses."""
from backend.extensions import db
from backend.models import utcnow

# Question types supported by the rule-based adaptive engine.
QTYPE_CHOICE = "multiple_choice"
QTYPE_LOGIC = "logical_reasoning"
QTYPE_SCENARIO = "scenario"
QTYPE_SHORT = "short_answer"


class Question(db.Model):
    """One question in the bank.

    difficulty: 1 = foundation, 2 = intermediate, 3 = advanced.
    competency: the specific capability being probed (shown in the result report).
    dimension:  which of the six SkillTrace dimensions the competency belongs to.
    """

    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    external_id = db.Column(db.String(40), unique=True, index=True)  # stable id from JSON
    category = db.Column(db.String(60), nullable=False, index=True)
    dimension = db.Column(db.String(40), nullable=False, index=True)
    competency = db.Column(db.String(120), nullable=False)
    difficulty = db.Column(db.Integer, nullable=False, default=2)
    qtype = db.Column(db.String(32), nullable=False, default=QTYPE_CHOICE)
    prompt = db.Column(db.Text, nullable=False)
    scenario = db.Column(db.Text)
    options = db.Column(db.JSON, default=list)          # list[str] for choice questions
    correct_index = db.Column(db.Integer)               # index into options
    expected_keywords = db.Column(db.JSON, default=list)  # for short answers
    min_keywords = db.Column(db.Integer, default=2)
    explanation = db.Column(db.Text)

    responses = db.relationship("AssessmentResponse", back_populates="question")

    @property
    def options_list(self) -> list[str]:
        return list(self.options or [])

    @property
    def is_open_ended(self) -> bool:
        return self.qtype == QTYPE_SHORT

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Question {self.external_id} d{self.difficulty} {self.competency}>"


class AssessmentSession(db.Model):
    """A single adaptive assessment run for one category."""

    __tablename__ = "assessment_sessions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    category = db.Column(db.String(60), nullable=False)
    difficulty = db.Column(db.Integer, default=2, nullable=False)   # current level
    start_difficulty = db.Column(db.Integer, default=2, nullable=False)
    status = db.Column(db.String(20), default="in_progress", nullable=False)
    served_ids = db.Column(db.JSON, default=list)        # question ids already shown
    current_question_id = db.Column(db.Integer, db.ForeignKey("questions.id"))
    correct_count = db.Column(db.Integer, default=0)
    question_count = db.Column(db.Integer, default=0)
    result = db.Column(db.JSON)                          # competency breakdown snapshot
    started_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    completed_at = db.Column(db.DateTime)

    user = db.relationship("User", back_populates="sessions")
    current_question = db.relationship("Question", foreign_keys=[current_question_id])
    responses = db.relationship(
        "AssessmentResponse", back_populates="session", cascade="all, delete-orphan",
        order_by="AssessmentResponse.id",
    )

    @property
    def served_list(self) -> list[int]:
        return list(self.served_ids or [])

    @property
    def progress_percent(self) -> int:
        from config import BaseConfig

        return min(100, int(round(self.question_count / BaseConfig.ASSESSMENT_MAX_QUESTIONS * 100)))


class AssessmentResponse(db.Model):
    """A recorded answer with the score awarded by the rule-based evaluator."""

    __tablename__ = "assessment_responses"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(
        db.Integer, db.ForeignKey("assessment_sessions.id"), nullable=False, index=True
    )
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    dimension = db.Column(db.String(40), nullable=False)
    competency = db.Column(db.String(120), nullable=False)
    difficulty = db.Column(db.Integer, nullable=False)
    answer_index = db.Column(db.Integer)
    answer_text = db.Column(db.Text)
    awarded = db.Column(db.Float, default=0.0)   # 0.0 - 1.0
    is_correct = db.Column(db.Boolean, default=False)
    matched_keywords = db.Column(db.JSON, default=list)
    feedback = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    session = db.relationship("AssessmentSession", back_populates="responses")
    question = db.relationship("Question", back_populates="responses")
