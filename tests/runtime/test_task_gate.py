from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "assets" / "project-template" / "scripts"))

from validate_task import can_complete_task


def test_verification_failure_blocks_completion():
    task = {"review_required": False, "evidence_required": False}
    ok, errors = can_complete_task(task, verification_passed=False)
    assert ok is False
    assert "verification" in errors[0]


def test_reviewer_failure_blocks_completion():
    task = {"review_required": True, "evidence_required": False}
    ok, errors = can_complete_task(task, review={"result": "fail", "blocking_findings": ["x"]}, verification_passed=True)
    assert ok is False
    assert any("review" in error for error in errors)


def test_review_and_verification_pass():
    task = {"review_required": True, "evidence_required": False}
    ok, errors = can_complete_task(task, review={"result": "pass", "blocking_findings": []}, verification_passed=True)
    assert ok is True
    assert errors == []
