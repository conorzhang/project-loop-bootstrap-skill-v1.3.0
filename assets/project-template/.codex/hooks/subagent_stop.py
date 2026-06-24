from _common import *

data = read_stdin_json()
agent_type = data.get("agent_type", "")
try:
    task = current_task()
    if agent_type not in {"runtime_reviewer", "evidence_reviewer", "final_reviewer"}:
        emit_json({"continue": True})
        raise SystemExit(0)

    if not task:
        emit_json({
            "continue": False,
            "stopReason": "Reviewer stopped but no current task exists."
        })
        raise SystemExit(0)

    review_file = task.get("review_output_file")
    if not review_file:
        emit_json({
            "continue": False,
            "stopReason": "Current task does not declare review_output_file."
        })
        raise SystemExit(0)

    ok, reason = valid_review_result(project_root() / review_file, task.get("task_id"))
    if not ok:
        emit_json({
            "continue": False,
            "stopReason": reason,
            "systemMessage": "Parent must mark review_failed; do not treat this task as reviewed."
        })
        raise SystemExit(0)

    append_jsonl(control_path("events.jsonl"), {
        "timestamp": utc_now(),
        "event": "SubagentStop",
        "agent_type": agent_type,
        "task_id": task.get("task_id"),
        "review_file": review_file
    })
    emit_json({"continue": True})
except Exception as exc:
    emit_json({
        "continue": False,
        "stopReason": f"Reviewer output validation failed: {exc}"
    })
