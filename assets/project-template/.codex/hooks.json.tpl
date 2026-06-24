{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|resume|clear|compact",
        "hooks": [
          {
            "type": "command",
            "command": "{{PYTHON_COMMAND}} \"{{PROJECT_ROOT}}/.codex/hooks/session_start.py\"",
            "commandWindows": "{{PYTHON_COMMAND_WINDOWS}} \"{{PROJECT_ROOT_WINDOWS}}\\.codex\\hooks\\session_start.py\"",
            "timeout": 30,
            "statusMessage": "Loading loop state"
          }
        ]
      }
    ],
    "PreToolUse": [
      {
        "matcher": "Bash|apply_patch|Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "{{PYTHON_COMMAND}} \"{{PROJECT_ROOT}}/.codex/hooks/pre_tool_use.py\"",
            "commandWindows": "{{PYTHON_COMMAND_WINDOWS}} \"{{PROJECT_ROOT_WINDOWS}}\\.codex\\hooks\\pre_tool_use.py\"",
            "timeout": 30,
            "statusMessage": "Checking loop policy"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Bash|apply_patch|Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "{{PYTHON_COMMAND}} \"{{PROJECT_ROOT}}/.codex/hooks/post_tool_use.py\"",
            "commandWindows": "{{PYTHON_COMMAND_WINDOWS}} \"{{PROJECT_ROOT_WINDOWS}}\\.codex\\hooks\\post_tool_use.py\"",
            "timeout": 30,
            "statusMessage": "Recording loop progress"
          }
        ]
      }
    ],
    "PreCompact": [
      {
        "matcher": "manual|auto",
        "hooks": [
          {
            "type": "command",
            "command": "{{PYTHON_COMMAND}} \"{{PROJECT_ROOT}}/.codex/hooks/pre_compact.py\"",
            "commandWindows": "{{PYTHON_COMMAND_WINDOWS}} \"{{PROJECT_ROOT_WINDOWS}}\\.codex\\hooks\\pre_compact.py\"",
            "timeout": 30,
            "statusMessage": "Saving loop checkpoint"
          }
        ]
      }
    ],
    "PostCompact": [
      {
        "matcher": "manual|auto",
        "hooks": [
          {
            "type": "command",
            "command": "{{PYTHON_COMMAND}} \"{{PROJECT_ROOT}}/.codex/hooks/post_compact.py\"",
            "commandWindows": "{{PYTHON_COMMAND_WINDOWS}} \"{{PROJECT_ROOT_WINDOWS}}\\.codex\\hooks\\post_compact.py\"",
            "timeout": 30,
            "statusMessage": "Restoring loop context"
          }
        ]
      }
    ],
    "SubagentStop": [
      {
        "matcher": "runtime_reviewer|evidence_reviewer|final_reviewer",
        "hooks": [
          {
            "type": "command",
            "command": "{{PYTHON_COMMAND}} \"{{PROJECT_ROOT}}/.codex/hooks/subagent_stop.py\"",
            "commandWindows": "{{PYTHON_COMMAND_WINDOWS}} \"{{PROJECT_ROOT_WINDOWS}}\\.codex\\hooks\\subagent_stop.py\"",
            "timeout": 30,
            "statusMessage": "Validating reviewer output"
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "{{PYTHON_COMMAND}} \"{{PROJECT_ROOT}}/.codex/hooks/stop_gate.py\"",
            "commandWindows": "{{PYTHON_COMMAND_WINDOWS}} \"{{PROJECT_ROOT_WINDOWS}}\\.codex\\hooks\\stop_gate.py\"",
            "timeout": 30,
            "statusMessage": "Checking loop turn integrity"
          }
        ]
      }
    ]
  }
}
