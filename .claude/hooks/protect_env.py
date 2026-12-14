"""PreToolUse hook: stop Claude Code from reading or editing the .env file."""


import json
import re
import sys
from pathlib import Path

# 1. The harness sends the tool call as JSON on stdin
data = json.load(sys.stdin)
tool_name = data.get("tool_name", "")
tool_input = data.get("tool_input", {})

FILE_TOOLS = {"Read", "Edit", "Write", "MultiEdit"}
SHELL_TOOLS = {"Bash", "PowerShell"}

# Matches ".env" as a whole word in a shell command, but NOT ".env.example"
ENV_IN_COMMAND = re.compile(r"(^|[\s/\\\"'])\.env($|[\s\"';|>])")


def is_env_file(path_str: str) -> bool:
    return Path(path_str).name == ".env"


blocked = False
if tool_name in FILE_TOOLS:
    blocked = is_env_file(tool_input.get("file_path", ""))
elif tool_name in SHELL_TOOLS:
    blocked = bool(ENV_IN_COMMAND.search(tool_input.get("command", "")))
    
if blocked:
    # 2. Exit code 2 = BLOCK. stderr is sent back to Claude as the reason.
    print(
        "Blocked by protect_env hook: .env contains secrets. "
        "Do not read or modify it; ask the user instead.",
        file=sys.stderr,
    )
    sys.exit(2)

# 3. Exit code 0 = allow
sys.exit(0)