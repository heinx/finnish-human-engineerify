# finnish-human-engineerify

An agent skill that cleans up a software project after agentic development has over-built it: fewer layers, no dead code, one short README, and agent instructions that keep it that way.

## TL;DR

Claude Code:

    claude plugin marketplace add heinx/finnish-human-engineerify
    claude plugin install finnish-human-engineerify@heinx

Then, in the project you want cleaned:

    Engineerify this project.

The agent surveys the project, shows a plan, asks how far to go, and works through it on a new branch.

## Install elsewhere

GitHub Copilot CLI:

    copilot plugin marketplace add heinx/finnish-human-engineerify
    copilot plugin install finnish-human-engineerify@heinx

Codex, or any agent that reads the Agent Skills format:

    gh skill install heinx/finnish-human-engineerify finnish-human-engineerify --agent codex --scope user

Claude chat: build the `.skill` file (see Development) and upload it under Customize > Skills.

By hand: copy `skills/finnish-human-engineerify/` into `~/.agents/skills/`, `~/.claude/skills/` or `~/.copilot/skills/`.

To pin a release, add the tag: `heinx/finnish-human-engineerify@v0.1.0` for the marketplace, `finnish-human-engineerify@v0.1.0` for `gh skill install`.

## Usage

    Engineerify this project.
    Review only: what would you simplify here? Change nothing.
    Docs only: replace the Markdown pile with a README.
    Clean up AGENTS.md so the next session stops over-building.

The plan sorts changes into safe, judgement and big. You then choose:

| Choice | What happens |
|---|---|
| Bold | The whole plan is carried out, big items included. |
| Careful | The agent stops and offers options before each big or debatable change. |
| Safe parts only | Big items are left as proposals. |

In every mode the agent stops before anything irreversible or outside the working tree.

The survey script also runs on its own. It needs Python 3 and changes nothing:

    python3 skills/finnish-human-engineerify/scripts/survey.py path/to/project

Part of its output for a small sample project:

    Project age
      First commit   2026-12-01  (0 hours ago)
      Commits        1
      Tags           0
      Young and unreleased: talk of legacy, migrations and old ways is
      probably invented, and compatibility code has nobody to be compatible with.

    Documentation
      6 files, 609 lines; code is 20 lines
      30.45 lines of documentation per line of code

    Agent instruction files
       lines  shouted  history  mess-makers
           7        3        5            6  CLAUDE.md
      CLAUDE.md:4: After each task, update STATUS.md and write a summary to docs/.

## Development

    skills/finnish-human-engineerify/
      SKILL.md                         workflow, modes, what stays
      references/code.md               code and architecture passes
      references/docs.md               README and Markdown triage
      references/agent-instructions.md AGENTS.md, CLAUDE.md and the like
      assets/agent-rules.md            rules to paste into an agent file
      scripts/survey.py                read-only survey
    .claude-plugin/                    plugin and marketplace manifests

Check the manifests:

    claude plugin validate .

Build the file for Claude chat:

    (cd skills && zip -r ../finnish-human-engineerify.skill finnish-human-engineerify)

A release is a git tag. There is no version field to keep in step with it.

The copy in a claude.ai account does not follow this repository. Upload the new `.skill` file after each change you want there.

## Status

- The skill has not yet been run from start to finish on a real project.
- The survey script has been run on a small made-up project only, and has no tests.
- Installing as a Claude Code plugin was tested from a local folder. Installing from GitHub, the Copilot CLI commands and `gh skill install` are written from the tools' documentation and have not been run.

## License

MIT. See `LICENSE`.
