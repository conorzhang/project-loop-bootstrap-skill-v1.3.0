# Test Report

- Version: 1.3.0
- Result: PASS
- Total automated tests: 47
  - Bootstrap tests: 13
  - Runtime and integration tests: 34
- Standalone Runtime export: PASS
- Standalone project initialization: PASS
- Pause deadlock end-to-end regression: PASS
- Archive cleanliness: PASS

## Bootstrap tests

```text
.............
----------------------------------------------------------------------
Ran 13 tests

OK
```

## Runtime and integration tests

```text
..................................                                       [100%]
34 passed
```

## Verified behaviors

- Paused projects reject business writes but allow control-plane commands.
- `loopctl resume` preserves current task, phase and pre-pause next action.
- Stop Hook acknowledges pause with `continue:false` and never returns `decision:block`.
- Invalid state fails closed while leaving diagnosis available.
- stale heartbeat/progress only produce warnings by default.
- deterministic no-progress fuse requests pause without creating `PAUSE_REQUESTED`.
- legacy state and pause markers migrate to schema v2 without losing task position.
- exported standalone template does not contain the Bootstrap Skill or Python cache files.
- generated projects contain Hook, Reviewer, Watchdog, control CLI and command templates.
