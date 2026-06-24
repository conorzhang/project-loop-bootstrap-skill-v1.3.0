from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "assets" / "project-template" / "scripts"))

from atomic_state import content_fingerprint


def test_content_fingerprint_changes_only_on_content(tmp_path):
    target = tmp_path / "out.md"
    target.write_text("alpha", encoding="utf-8")
    first = content_fingerprint([target])
    target.write_text("alpha", encoding="utf-8")
    second = content_fingerprint([target])
    target.write_text("beta", encoding="utf-8")
    third = content_fingerprint([target])
    assert first == second
    assert third != first
