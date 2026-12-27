"""Evidence verification and profile aggregation tests."""
import io

from backend.extensions import db
from backend.models import Evidence, SkillSignal
from backend.services import evaluation_service, profile_service, upload_service


def _upload(client, name="notes.txt", content=b"hello"):
    return client.post(
        "/evidence/new",
        data={
            "title": "Test evidence item",
            "item_type": "document",
            "dimension": "technical",
            "competency": "Reading code",
            "description": "A short document describing a script I wrote.",
            "contribution": (
                "I wrote the script myself, tested it on three input files and fixed the parsing bug "
                "that appeared when a line was empty. I used Python and the csv module."
            ),
            "file": (io.BytesIO(content), name),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )


def test_evidence_upload_is_accepted(logged_in_client, app):
    response = _upload(logged_in_client)
    assert response.status_code == 200
    with app.app_context():
        evidence = Evidence.query.first()
        assert evidence is not None
        assert evidence.verification_status == "pending"
        # An upload alone must NOT create an evidence signal.
        assert SkillSignal.query.filter_by(source="evidence").count() == 0


def test_forbidden_file_type_rejected(logged_in_client, app):
    response = _upload(logged_in_client, name="payload.exe", content=b"MZ")
    with app.app_context():
        assert Evidence.query.count() == 0
    assert b"Unsupported file type" in response.data


def test_verification_promotes_to_verified(logged_in_client, app):
    _upload(logged_in_client)
    with app.app_context():
        evidence_id = Evidence.query.first().id

    response = logged_in_client.post(
        f"/evidence/{evidence_id}/verify",
        data={
            "answer_problem": (
                "Students need a quick way to check their timetable and the tool shows clashes before "
                "they register, which saves a trip to the office."
            ),
            "answer_contribution": (
                "I built the parser and the UI myself and used Python with Flask to serve it."
            ),
            "answer_challenge": (
                "The hardest part was odd input formats. Next time I would write the parser tests first."
            ),
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    with app.app_context():
        evidence = db.session.get(Evidence, evidence_id)
        assert evidence.verification_status in ("verified", "partial")
        assert evidence.verification_score > 0
        assert SkillSignal.query.filter_by(source="evidence").count() == 1


def test_verification_rubric_thresholds():
    weak = evaluation_service.verify_evidence("", [])
    assert weak["status"] == "pending"
    assert weak["score"] < 0.4

    strong = evaluation_service.verify_evidence(
        "I built this project myself over two weeks using Python and a small database, and I tested it "
        "with five classmates before the deadline, fixing the bugs they reported.",
        [
            {"key": "problem", "answer": "Students could not find past papers easily, so the site lists them in one searchable page for the whole department."},
            {"key": "contribution", "answer": "I wrote the parser and the search page myself and used Flask and SQLite to store the records."},
            {"key": "challenge", "answer": "The hardest part was inconsistent file names; next time I would validate uploads earlier."},
        ],
    )
    assert strong["status"] == "verified"
    assert strong["score"] >= 0.75


def test_upload_helper_rejects_bad_extension(tmp_path):
    class FakeFile:
        filename = "run.sh"

        def save(self, path):
            with open(path, "wb") as handle:
                handle.write(b"#!/bin/sh")

    try:
        upload_service.save_upload(FakeFile(), str(tmp_path), {"pdf", "txt"}, 1024)
    except upload_service.UploadError as error:
        assert "Unsupported file type" in str(error)
    else:  # pragma: no cover
        raise AssertionError("upload should have been rejected")


def test_interest_never_creates_a_competency_level(app, student):
    with app.app_context():
        profile_service.add_signal(
            user_id=student.id, dimension="creative",
            competency="Creative thinking & design", source="discovery",
            strength=0.2, confidence=0.15, note="Interest only", is_evidence=False,
        )
        summaries = profile_service.dimension_summaries(student)
        assert summaries["creative"]["level"] == "not_assessed"
        assert summaries["creative"]["evidence_count"] == 0
        # The interest is still visible for recommendations.
        assert summaries["creative"]["interests"]


def test_levels_progress_with_evidence(app, student):
    with app.app_context():
        one = profile_service.add_signal(
            user_id=student.id, dimension="technical", competency="Debugging",
            source="challenge", strength=0.8, confidence=0.5,
        )
        summaries = profile_service.dimension_summaries(student)
        assert summaries["technical"]["level"] == "insufficient"  # one weak signal

        profile_service.add_signal(
            user_id=student.id, dimension="technical", competency="Reading code",
            source="challenge", strength=0.85, confidence=0.8,
        )
        summaries = profile_service.dimension_summaries(student)
        assert summaries["technical"]["level"] == "demonstrated"
        assert one is not None


def test_weak_result_is_developing_not_permanent(app, student):
    with app.app_context():
        for competency in ("Debugging", "Reading code"):
            profile_service.add_signal(
                user_id=student.id, dimension="technical", competency=competency,
                source="assessment", strength=0.2, confidence=0.8,
            )
        summaries = profile_service.dimension_summaries(student)
        assert summaries["technical"]["level"] == "developing"
        assert LEVELS_LABEL(summaries["technical"]["level"]) == "Developing"


def LEVELS_LABEL(code):  # tiny helper keeps the assertion readable
    from backend.services.competency_map import LEVELS

    return LEVELS[code]["label"]
