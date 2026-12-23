"""Check a project's tooling manifest on this machine, or render it as Markdown.

Usage: python tooling.py check MANIFEST      exit code 0 = all required items found, 1 = something is missing
       python tooling.py render MANIFEST     prints TOOLING.md

It never installs anything and never runs a command from the manifest: the manifest comes with a repository and is
not trusted. For a command-line tool it only runs `<name> --version`.
"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

CLAUDE = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
KINDS = ("plugin", "skill", "mcp", "cli", "path", "manual")
REQUIRED = ("name", "kind", "needed_for", "install")


def load(path):
    items = json.loads(Path(path).read_text("utf-8"))["items"]
    for item in items:
        missing = [field for field in REQUIRED if not item.get(field)]
        if missing or item["kind"] not in KINDS or not isinstance(item["install"], list):
            sys.exit(f"Bad item {item.get('name', '?')}: needs {', '.join(REQUIRED)}; kind one of "
                     f"{', '.join(KINDS)}; install is a list")
    return items


def read_json(path):
    try:
        return json.loads(path.read_text("utf-8"))
    except (OSError, ValueError):
        return {}


def check(item, root):
    """Returns (state, detail); state is ok, missing or ask."""
    name, kind = item["name"], item["kind"]
    if kind == "plugin":
        installs = read_json(CLAUDE / "plugins" / "installed_plugins.json").get("plugins", {}).get(name)
        if not installs:
            return "missing", ""
        if read_json(CLAUDE / "settings.json").get("enabledPlugins", {}).get(name) is False:
            return "missing", "installed but disabled"
        return "ok", installs[0].get("version", "")
    if kind == "skill":
        places = (CLAUDE / "skills" / name, root / ".claude" / "skills" / name)
        return ("ok", "") if any((p / "SKILL.md").is_file() for p in places) else ("missing", "")
    if kind == "path":
        path = Path(os.path.expandvars(os.path.expanduser(item.get("path", name))))
        return ("ok", "") if (root / path).exists() else ("missing", str(path))
    if kind == "cli":
        exe = shutil.which(name) if re.fullmatch(r"[\w.+-]+", name) else None
        if not exe or Path(exe).resolve().is_relative_to(root):
            return "missing", "not on PATH"
        try:
            run = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL)
            return "ok", ((run.stdout or run.stderr).strip().splitlines() or [""])[0][:60]
        except (OSError, subprocess.TimeoutExpired):
            return "ok", "version unknown"
    return "ask", "look at the session's tool list" if kind == "mcp" else item.get("detect", "only the user can confirm")


def do_check(items, root):
    failed = False
    for item in items:
        state, detail = check(item, root)
        optional = item.get("optional", False)
        failed |= state == "missing" and not optional
        wanted = f" (handoff had {item['version']})" if item.get("version") else ""
        print(f"[{state.upper():7}] {item['kind']}: {item['name']}{' (optional)' if optional else ''}  {detail}{wanted}")
        if state != "ok":
            print(f"          needed for: {item['needed_for']}")
            print(f"          source:     {item.get('source', 'not recorded')}")
            for step in item["install"]:
                print(f"          install:    {step}")
    return 1 if failed else 0


def how_to_detect(item):
    name = item["name"]
    return {"plugin": f"`claude plugin list` shows `{name}`", "skill": f"`~/.claude/skills/{name}/SKILL.md` or `.claude/skills/{name}/SKILL.md` exists",
            "cli": f"`{name} --version`", "path": f"`{item.get('path', name)}` exists, from the repository root",
            "mcp": "the session's tool list, or `claude mcp list`", "manual": item.get("detect", "ask the user")}[item["kind"]]


def render(items):
    cell = lambda text: str(text).replace("|", "\\|").replace("\n", " ")
    lines = ["# Tools this project needs\n\nMade from `tooling.json`; edit that file, not this one. Ask the user before each "
          "install.\n\n| Item | Kind | Version at handoff | Needed for | How to detect | Source | Install |\n|---|---|---|---|---|---|---|"]
    for i in items:
        steps = "<br>".join(f"{n}. {cell(s)}" for n, s in enumerate(i["install"], 1))
        name = f"`{i['name']}`" + (" (optional)" if i.get("optional") else "")
        lines.append(f"| {name} | {i['kind']} | {cell(i.get('version', ''))} | {cell(i['needed_for'])} | {how_to_detect(i)} "
              f"| {cell(i.get('source', 'not recorded'))} | {steps} |")
    return "\n".join(lines) + "\n"


def repo_root(manifest):
    folder = Path(manifest).resolve().parent
    return next((p for p in [folder, *folder.parents] if (p / ".git").exists()), folder)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 3 or sys.argv[1] not in ("check", "render"):
        sys.exit(__doc__)
    loaded = load(sys.argv[2])
    if sys.argv[1] == "render":
        sys.stdout.write(render(loaded))
    else:
        code = do_check(loaded, repo_root(sys.argv[2]))
        rendered = Path(sys.argv[2]).with_name("TOOLING.md")
        if rendered.is_file() and rendered.read_text("utf-8-sig").split() != render(loaded).split():
            print("\nWARNING: TOOLING.md differs from the manifest. Compare them before you trust an install command.")
        sys.exit(code)
