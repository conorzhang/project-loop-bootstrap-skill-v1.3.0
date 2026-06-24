from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "assets" / "project-template" / "scripts"))

from atomic_state import (
    ValidationError,
    assert_phase_transition,
    assert_status_transition,
    atomic_write_json,
    read_json,
)


def test_atomic_write_interrupt_recovery(tmp_path):
    target = tmp_path / "state.json"
    atomic_write_json(target, {"a": 1})
    atomic_write_json(target, {"a": 2})
    assert read_json(target) == {"a": 2}
    assert not list(tmp_path.glob("*.tmp"))


def test_legal_status_transition():
    assert_status_transition("initializing", "ready")
    assert_phase_transition("precheck", "select")


def test_illegal_status_transition_rejected():
    try:
        assert_status_transition("completed", "active")
    except ValidationError:
        return
    raise AssertionError("illegal transition was not rejected")


def test_json_roundtrip_valid(tmp_path):
    target = tmp_path / "x.json"
    atomic_write_json(target, {"nested": [1, 2, 3]})
    json.loads(target.read_text())
