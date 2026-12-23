# The handoff documents

Write for a reader with no memory of the project. Spell out each abbreviation once. Full sentences, exact paths and
commands. Leave out what the reader can see faster in the code.

## HANDOFF.md: required sections, in this order

1. **Start here**: date, repository, branch, the last commit that changed code, and the reading order.
   Then how to get the project on a new computer: the programs and login that come before the clone, and the clone command.
   Then the first-run steps for a reader without this skill: "Check the tools in `TOOLING.md`. Ask the user before you
   install anything. Then do the next action."
2. **Product and rules**: two or three sentences on the product, then the rules the user set, each with its reason if known.
3. **State**: what is finished, build and test commands with the result you saw, what is unfinished or broken.
4. **Next action**: the first concrete step, then the ones after it. What must be true before it starts.
5. **Waiting for the user**: decisions, answers, logins. Write "nothing" if there is nothing.
6. **How work runs**: branches, reviews, commits, boards, the user's preferences.
7. **Only on this computer**: every ignored or outside file, with what is lost without it and how to get it back.
8. **Documents**: one line for each other document.

## ARCHITECTURE.md

Purpose and boundaries, parts and their place, the main flow step by step, formats and versions, rules that must hold and
the test that proves each, how to extend it, known limits. Check every statement against the code; for a
large document, let a reviewer subagent do it and return file and line for each error.

## ROADMAP.md: required tables

- **Next**: agreed work in order, with a link to the board or plan.
- **Ideas**: `Idea | From (who, when, source file) | Why not now | What would start it`.
- **Open questions**: `Question | Who can answer | What it blocks`.
- **Tried or rejected**: `What | Why | Source`. This stops the next session from proposing it again.

A source must be a file in the repository or "the user, date". An ignored ledger does not reach a clone: copy its text here
instead of citing it. Check each source and section number after writing.

Write "not stated" where a reason was never given. Do not invent one. If two documents disagree about an idea, name
the one that holds and correct the other.

## tooling.json

```json
{
  "items": [
    {
      "name": "superpowers@superpowers-marketplace",
      "kind": "plugin",
      "version": "7.1.0",
      "needed_for": "plans and subagent execution (skills: writing-plans, subagent-driven-development)",
      "source": "GitHub obra/superpowers-marketplace",
      "install": [
        "claude plugin marketplace add obra/superpowers-marketplace",
        "claude plugin install superpowers@superpowers-marketplace"
      ]
    }
  ]
}
```

| `kind` | `name` | Detected by |
|---|---|---|
| `plugin` | `plugin@marketplace` | Claude Code's list of installed plugins |
| `skill` | folder name of a personal or project skill | `SKILL.md` in the skills folder |
| `cli` | program name | on PATH, then `--version` |
| `path` | short name, plus a field `path` | the file or folder exists; relative to the repository, `~` allowed |
| `mcp` | server name | the session's tool list (the script prints ASK) |
| `manual` | login, key, setting | the user (the script prints ASK) |

Required: `name`, `kind`, `needed_for`, `install` (a list; for things that cannot be installed, the sentence that says who
supplies them). Optional: `version`, `source`, `detect` for a `manual` item (text such as `gh auth status`;
the script shows it and does not run it), `optional: true` for tools the next action does not need. Skills
of a plugin belong in the plugin's `needed_for`. Never put a secret or a private address in this file.

## Reader questions

Give these to a subagent together with the repository path. It must use only the repository, change and install nothing, and answer
with file and line or "not found".

1. What is the product, what is finished, and what is the exact next action?
2. Which rules must never be broken?
3. Which future ideas exist, from whom, and why were they postponed? Does any document hold an idea that `ROADMAP.md` lacks?
4. What was tried or rejected, and why?
5. On an empty computer: how do you detect and install each skill, plugin, server, program and outside file? Which could you not restore?
6. What exists only on the old computer?
7. What waits for the user?
8. Which statements are wrong, outdated, repeated or contradictory? Check commands, paths, versions and git state.
9. Where did you have to guess?
