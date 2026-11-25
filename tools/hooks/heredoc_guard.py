#!/usr/bin/env python3
"""PreToolUse hook on Bash and PowerShell: refuse a backslash-bearing script passed inline to an interpreter.

behaviour-rules.md rule 5 (LaTeX and regex patches go through a script file) and the
cross-cutting "write multi-line scripts to a file" rule: the shell can de-double backslashes
in a heredoc, a `python -c` string or a sed expression, and the mangled script then runs and
reports success. The rule was broken three times in one session because it was not in
context at the moment; this hook puts it there.

Denies, with the rule as the reason, a command that
  - feeds a heredoc whose body holds a backslash to python, node, perl, ruby or Rscript, or
  - passes a backslash inside `python -c`, `node -e`, `perl -e` or an inline sed/awk script, or
  - (PowerShell) feeds an interpreter a here-string (@'...'@ or @"..."@) whose body holds a
    backslash, or passes a backslash inside a `powershell -Command` / `pwsh -c` string (from
    either shell: two layers of quoting, and Windows PowerShell 5.1 strips embedded quotes from
    native arguments).
Everything else passes. A command that really needs it carries the marker
`heredoc-guard: ok` (in a trailing shell comment) and passes.

Registered for the Bash and the PowerShell tool (kitlib.HOOKS). Reads the hook JSON on stdin;
prints a PreToolUse decision on stdout; exits 0.
"""
import json
import re
import sys

TOOLS = ("Bash", "PowerShell")
INTERP = r"(?:python3?|py|node|perl|ruby|Rscript)(?:\.exe)?"
HEREDOC = re.compile(r"\b" + INTERP + r"\b[^\n]*<<-?\s*(['\"]?)(\w+)\1[^\n]*\n(.*?)\n\s*\2\s*(?:\n|$)", re.S)
HEREDOC_PIPE = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\|\s*" + INTERP + r"\b[^\n]*\n(.*?)\n\s*\2\s*(?:\n|$)", re.S)
INLINE = re.compile(r"\b(?:" + INTERP + r")\s+(?:-\w+\s+)*-[ce]\s+(\"(?:[^\"\\]|\\.)*\"|'[^']*')", re.S)
SEDAWK = re.compile(r"\b(?:sed|awk|gawk)\b(?:\s+-[\w-]+)*\s+(\"(?:[^\"\\]|\\.)*\"|'[^']*')", re.S)
# a PowerShell here-string: @' or @" ends its line, the body runs to a line that opens with '@ or "@
HERESTRING = re.compile(r"@(['\"])[ \t]*\r?\n(.*?)\r?\n\1@", re.S)
PSCOMMAND = re.compile(r"\b(?:powershell|pwsh)(?:\.exe)?\b(?:\s+-(?!c\b|command\b)\w+)*\s+-(?:c|command)\s+"
                       r"(\"(?:[^\"\\]|\\.)*\"|'[^']*')", re.S | re.I)
MARKER = "heredoc-guard: ok"

REASON = ("Blocked by the heredoc guard (behaviour-rules rule 5): this command passes a script "
          "holding a backslash through the shell (heredoc, -c/-e string or inline sed/awk), "
          "where backslashes can be de-doubled and the mangled script still reports success. "
          "Write the script to a file with the Write tool (the scratchpad is fine) and run the "
          "file, or make the edit with the Edit tool. If the backslash is deliberate and safe, "
          "add the comment '# " + MARKER + "' to the command.")


def offending(cmd: str, tool: str = "Bash") -> bool:
    if MARKER in cmd:
        return False
    for pat in (HEREDOC, HEREDOC_PIPE):
        for m in pat.finditer(cmd):
            if "\\" in m.group(3):
                return True
    for pat in (INLINE, SEDAWK, PSCOMMAND):
        for m in pat.finditer(cmd):
            if "\\" in m.group(1):
                return True
    if tool == "PowerShell":
        for m in HERESTRING.finditer(cmd):
            if "\\" not in m.group(2):
                continue
            # a here-string is data until an interpreter reads it as its script: piped straight
            # into one, or held in a variable that is then passed to -c / -e. Written to a file
            # (Set-Content, Out-File) it is the guard's own advice and passes.
            after = cmd[m.end():]
            if re.match(r"\s*\|\s*" + INTERP + r"\b", after, re.I):
                return True
            var = re.search(r"(\$\w+)\s*=\s*$", cmd[:m.start()])
            if var and re.search(INTERP + r"\b[^\n|;]*\s-[ce]\s+" + re.escape(var.group(1)) + r"\b", after, re.I):
                return True
    return False


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except (ValueError, OSError):
        return 0  # never block on a malformed payload
    tool = data.get("tool_name")
    if tool not in TOOLS:
        return 0
    cmd = (data.get("tool_input") or {}).get("command") or ""
    if offending(cmd, tool):
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": REASON,
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
