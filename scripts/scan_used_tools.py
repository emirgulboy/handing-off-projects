"""List the skills, MCP servers and command-line tools that a project's sessions really used.

Reads Claude Code's saved session records. Prints names and counts only, never arguments or content.
Usage: python scan_used_tools.py [PROJECT_DIR ...] [--records DIR]
"""
import argparse, collections, json, os, re, shutil, sys
from pathlib import Path

CLAUDE = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
# Shell basics that every machine has; listing them would hide the tools that need installing.
BASICS = set("""awk basename bash cat cd chmod clear cmp cp curl cut cygpath date diff dirname du echo env exit expr
file find grep head hostname id kill ln ls md5sum mkdir mktemp more mv nl od paste perl printf ps pwd rm rmdir sed seq
set sh sha256sum sleep sort stat tail tar tasklist tee test time timeout touch tr true type uname uniq unzip wc where
which whoami xargs xxd cmd powershell sum start""".split())


def record_dirs(projects):
    """The project folder and its parents: a session may have been started in a workspace above the repo."""
    for project in projects:
        path = Path(project).resolve()
        for folder in [path, *path.parents][:3]:
            found = CLAUDE / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(folder))
            if folder != Path.home() and found.is_dir():
                yield found


def tool_uses(folder):
    for file in folder.rglob("*.jsonl"):  # includes subagent records
        with open(file, encoding="utf-8", errors="replace") as lines:
            for line in lines:
                if '"tool_use"' not in line:
                    continue
                try:
                    content = json.loads(line)["message"]["content"]
                except (ValueError, KeyError, TypeError):
                    continue
                for block in content if isinstance(content, list) else []:
                    if isinstance(block, dict) and block.get("type") == "tool_use":
                        yield block.get("name", ""), block.get("input") or {}


def commands(text):
    text = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?^\s*\1\s*$", "", text, flags=re.S | re.M)  # here-documents
    text = re.sub(r"'[^']*'|\"[^\"]*\"", "''", text)
    for part in re.split(r"&&|\|\||[;|\n(]", text):
        words = [w for w in part.split() if not re.match(r"^\w+=", w)]
        if words and re.fullmatch(r"[A-Za-z][\w.-]+", words[0]):
            yield re.sub(r"\.exe$", "", words[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("projects", nargs="*", default=["."])
    parser.add_argument("--records", action="append", default=[], help="read this record folder instead")
    args = parser.parse_args()
    folders = sorted({Path(r) for r in args.records} or set(record_dirs(args.projects)))
    if not folders:
        print("No session records found under", CLAUDE / "projects", "for:", *(Path(p).resolve() for p in args.projects))
        print("List the tools from the conversation and the project's documents instead.")
    found = {kind: collections.Counter() for kind in ("skill", "mcp server", "command")}
    for folder in folders:
        print("records:", folder)
        for name, given in tool_uses(folder):
            if name == "Skill":
                found["skill"][str(given.get("skill"))] += 1
            elif name.startswith("mcp__"):
                found["mcp server"][name.split("__")[1]] += 1
            elif name in ("Bash", "PowerShell"):
                found["command"].update(set(commands(str(given.get("command", "")))))
    for command in list(found["command"]):
        if command.lower() in BASICS or not shutil.which(command):
            del found["command"][command]
    for kind, counter in found.items():
        print(f"\n{kind}s used:" if counter else f"\n{kind}s used: none")
        for name, count in counter.most_common():
            print(f"  {count:5}  {name}")
    try:
        plugins = json.loads((CLAUDE / "plugins" / "installed_plugins.json").read_text("utf-8"))["plugins"]
    except (OSError, ValueError, KeyError):
        plugins = {}
    print("\nplugins installed here (a plugin can work through hooks without a skill call):")
    for name, installs in plugins.items():
        print(f"  {name}  {installs[0].get('version', '')}")


if __name__ == "__main__":
    main()
