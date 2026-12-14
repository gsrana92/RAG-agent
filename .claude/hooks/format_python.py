"""PostToolUse hook: run `ruff format` on any .py file Claude just edited."""


import json
import subprocess
import sys


data = json.loads(sys.stdin)
file_path = data.get("tool_input", {}).get("file_path", "")

if file_path.endswith(".py"):
    # sys.executable = the venv's python (settings.json starts the hook with it),
    # so `-m ruff` uses the ruff installed in .venv
    result = subprocess.run(
        [sys.executable, "-m", "ruff", "format", file_path],
        capture_output=True,
        text=True

    )
    if result.returncode != 0:
        # Exit 1 = non-blocking error: shown to you, but the edit stays
        print(f"ruff format failed: {result.stderr}", file=sys.stderr)
        sys.exit(1)

sys.exit(0)