{
  "schema_version": 2,
  "enabled": true,
  "poll_seconds": 30,
  "terminate_process": false,
  "pid_file": "00-control/CODEX.pid",
  "rules": {
    "invalid_state": {
      "action": "halt"
    },
    "stale_alive": {
      "threshold_seconds": 1800,
      "action": "warn"
    },
    "stale_progress": {
      "threshold_seconds": 7200,
      "action": "warn"
    },
    "no_progress_count": {
      "threshold": 3,
      "action": "pause"
    },
    "repeated_failures": {
      "threshold": 3,
      "action": "pause"
    },
    "stale_lock": {
      "threshold_seconds": 3600,
      "action": "pause"
    },
    "log_size": {
      "threshold_mb": 512,
      "action": "warn"
    }
  }
}
