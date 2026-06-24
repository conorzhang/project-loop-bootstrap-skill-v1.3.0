#!/usr/bin/env bash
set -euo pipefail

project_root="${1:-$(pwd)}"
cd "$project_root"

mkdir -p 00-control
commit="unavailable"
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git add -A
  if ! git diff --cached --quiet; then
    git commit -m "agent loop checkpoint" >/dev/null
  fi
  commit="$(git rev-parse --short HEAD 2>/dev/null || true)"
fi

{
  echo "# Checkpoint"
  echo
  echo "- created_at: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "- git_commit: ${commit}"
  echo "- note: checkpoint script never starts /goal"
} > 00-control/CHECKPOINT.md

echo "${commit}"
