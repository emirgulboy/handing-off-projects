"""Pack personal skills that have no public source into one zip, to carry to another machine.

Usage: python pack_skills.py OUTPUT.zip SKILL [SKILL ...]
Unpack the zip into ~/.claude/skills/. Refuses files that look like secrets and never overwrites a zip.
"""
import os, re, sys, zipfile
from pathlib import Path

SKILLS = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "skills"
SECRET_NAME = re.compile(r"(^\.env)|(\.(pem|key|pfx|p12)$)|(^id_(rsa|ed25519))|credential|secret", re.I)
SECRET_TEXT = re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY|sk-ant-[\w-]{20}|gh[pousr]_\w{20}|AKIA[0-9A-Z]{16}")
SKIP = {"__pycache__", ".git", "node_modules"}


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    files = []
    for name in sys.argv[2:]:
        folder = SKILLS / name
        if not re.fullmatch(r"[\w-]+", name) or not (folder / "SKILL.md").is_file():
            sys.exit(f"Not a personal skill: {name}")
        files += [f for f in folder.rglob("*") if f.is_file() and not SKIP & set(f.relative_to(folder).parts)]
    suspects = [f for f in files if SECRET_NAME.search(f.name) or SECRET_TEXT.search(f.read_bytes())]
    if suspects:
        sys.exit("Possible secrets, nothing packed:\n" + "\n".join(map(str, suspects)))
    if Path(sys.argv[1]).exists():
        sys.exit(f"Already exists, not overwritten: {sys.argv[1]}")
    with zipfile.ZipFile(sys.argv[1], "x", zipfile.ZIP_DEFLATED) as pack:
        for file in files:
            pack.write(file, file.relative_to(SKILLS))
    print(f"{len(files)} files -> {Path(sys.argv[1]).resolve()}")


if __name__ == "__main__":
    main()
