# handing-off-projects

A Claude Code skill that writes handoff documents at the end of a project session and resumes from them in a new one, also on
another computer.

- **Write**: collects the tools really used from the saved session records, gathers all future ideas in one roadmap, checks the
  documents against the project, and tests them with a reader who has no memory of it.
- **Resume**: finds missing skills, plugins and programs, asks about all of them in one question, installs only what the user
  picks, then explains where the project stands and which ideas exist.

## Install

```
git clone https://github.com/emirgulboy/handing-off-projects "$HOME/.claude/skills/handing-off-projects"
```

Start a new Claude Code session, then type `/handing-off-projects` or say "prepare the handoff". Update with `git pull` in that folder.
The scripts need Python 3.9 or newer and no packages.

## Files

| File | Purpose |
|---|---|
| `SKILL.md` | The two workflows |
| `references/documents.md` | Required sections of each document, manifest format, reader questions |
| `scripts/scan_used_tools.py` | Lists skills, MCP servers and programs used in a project's sessions (names and counts only) |
| `scripts/tooling.py` | Checks `tooling.json` on this computer or renders `TOOLING.md`; never installs anything |
| `scripts/pack_skills.py` | Packs personal skills without a public source into a zip; refuses files that look like secrets |
