from _common import *

data = read_stdin_json()
try:
    update_alive(data, "PreCompact")
    write_checkpoint(f"pre-compaction:{data.get('trigger')}")
    emit_json({
        "continue": True,
        "systemMessage": "Loop state and checkpoint were persisted before compaction."
    })
except Exception as exc:
    emit_json({
        "continue": False,
        "stopReason": f"Cannot safely compact because checkpoint persistence failed: {exc}"
    })
