from _common import *

data = read_stdin_json()
try:
    update_alive(data, "PostCompact")
    emit_json({
        "continue": True,
        "systemMessage": (
            "Conversation was compacted. Do not infer project state from the summary. "
            "Reload 00-control/STATE.json, QUEUE.json, CHECKPOINT.md, GOAL.md, "
            "LOOP_PROTOCOL.md, and the current task files."
        )
    })
except Exception as exc:
    emit_json({
        "continue": True,
        "systemMessage": f"Post-compaction state reload warning: {exc}"
    })
