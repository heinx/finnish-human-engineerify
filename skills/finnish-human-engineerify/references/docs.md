# Documentation

How to turn a pile of generated Markdown into a few documents a person will read. Read this before the litter pass and the documentation pass.

Contents: why agents leave so much · triage · which files survive · the README · a fresh project looks fresh · wording · agent instruction files · commit messages

## Why agents leave so much

An agent writes a document to show that work happened: a summary after each task, a status file, a plan, a migration guide for a change made an hour ago. Each made sense in its turn. Nobody ever decided that the project needed them. Together they bury the three things a reader came for: what is this, how do I run it, where do I change it.

They also go stale at once, because nothing keeps them in step with the code. A wrong document is worse than a missing one.

## Triage

List every documentation file, including ones in subdirectories and `docs/`. For each, do this in order.

**1. Extract before deleting.** Go through it looking for facts that are all three of:

- true: check each against the code or by running it,
- needed by someone who will use or change the project,
- not obvious from the code itself.

Typical survivors: the reason for a non-obvious decision, a setup step that is easy to get wrong, a limit of an external system, a command that is hard to guess. Typical non-survivors: descriptions of what each file contains, lists of completed work, restated code, plans, praise.

Collect the survivors. There are usually few: thousands of lines often reduce to a dozen sentences.

**2. Decide the file's fate.**

- Its survivors fit in the README or as a comment next to the code they explain: move them there and delete the file.
- It is a real reference that a reader will look things up in (API reference, operations runbook, protocol description), and it is true: keep it, cut it down, link it from the README.
- Otherwise: delete it.

Deleted files remain in git history. Say so in the report, so nobody feels something was lost.

**3. Do not archive.** No `docs/archive/`, no `OLD_README.md`. Git is the archive.

## Which files survive

| File | Keep when |
|---|---|
| `README.md` | Always. |
| `LICENSE` | Always, unchanged. |
| `CHANGELOG.md` | There are releases that people upgrade between. Entries say what changed for the user. Without releases, the git log is the changelog. |
| `CONTRIBUTING.md` | Outside contributors exist and there are rules they could not guess. Otherwise a "Development" section in the README covers it. |
| `SECURITY.md` | There is a real contact and someone will answer. |
| Decision records | The decision still constrains the code and the reason would otherwise be forgotten. A few sentences each. |
| `docs/` | The project is large enough that the README cannot hold it. A handful of files, each with one kind of reader. |
| `CLAUDE.md`, `AGENTS.md` and similar | Always, if present. Rewritten in their own pass; see "Agent instruction files" below. |

Everything named like `IMPLEMENTATION_SUMMARY`, `PHASE_2_COMPLETE`, `STATUS`, `PROGRESS`, `HANDOFF`, `SESSION_NOTES`, `REFACTOR_PLAN`, `MIGRATION_GUIDE` (in an unreleased project), `ANALYSIS`, `AUDIT_REPORT`, `FIXES`, `IMPROVEMENTS`, `ROADMAP`, `TODO` goes through triage and almost always ends in deletion.

Open tasks belong in the issue tracker. If there is none, a short "Not done" list in the README is enough. A roadmap with phases and quarters for a project one person started yesterday is fiction.

## The README

Written for someone who has thirty seconds to decide whether this is what they need, and then five minutes to get it running. Most projects fit in under a hundred lines.

```markdown
# name

One sentence saying what it is and what it is for.

## TL;DR

    install command
    run command

What you should see when it works.

## Usage

Two or three real examples: the command or code, and the actual output.

## Configuration

Only if there is any. A table of the options that exist: name, default, what it does.

## Development

    build command
    test command

Anything a contributor must know that the code does not show.

## How it works

Optional. A short paragraph or a small diagram, only if the structure is not
obvious from the directory listing.

## Status

What works. What does not. What is not done. Stated plainly, once.

## License
```

Rules for it:

- The first screen answers "what is it" and "how do I run it". Everything else comes after.
- Every command has been run and works as written. Paste real output, not imagined output.
- Examples use realistic values. An example is worth more than a paragraph describing the same thing.
- No table of contents under a hundred lines. No badges that link to nothing. No feature list of adjectives. No "Why this project?" essay. No architecture tour of every directory.
- The Status section is where the honesty goes. "Tested on macOS 15 only." "No authentication yet; do not expose to the internet." "Handles files up to about 1 GB; larger ones are slow." A reader trusts the rest of the README more for it.
- If a section would be empty, leave it out.

## A fresh project looks fresh

The survey reports the real age: first commit, number of commits, tags. Believe that over what the documents say.

In a project with days of history and no releases, remove from docs, comments and names:

- "legacy", "deprecated", "migrated from", "previously", "the old approach", "the new architecture", "v2 design", "backward compatible with",
- migration guides and upgrade notes,
- phases, milestones reached, goals achieved and postponed,
- descriptions of branches in development,
- a changelog with entries for a version nobody could have installed,
- version numbers that imply a past.

Describe the project in the present tense, as it is. Something that is not built yet is "not done", in one list.

In a project with real history and real users, the opposite care applies. Upgrade notes between released versions are valuable. Keep them, check them, and trim them to what someone upgrading needs.

## Wording

Write the way a competent colleague explains something at a whiteboard: plain words, in order, nothing to prove.

**Say what it does, not how good it is.** An adjective the reader cannot check is noise.

| Instead of | Write |
|---|---|
| "A powerful, production-ready, enterprise-grade solution for seamless data synchronisation" | "Copies changed rows from Postgres to S3 every five minutes." |
| "Blazing fast" | "Parses a 200 MB file in about 3 s on an M2 laptop." Or nothing, if nobody measured. |
| "Robust error handling" | "Retries failed uploads three times, then writes the row to `failed.csv`." |
| "Comprehensive test suite ✅" | "Tests cover parsing and upload. The scheduler is not tested." |
| "Leverages a modular plugin architecture" | "Each output format is one file in `formats/`." |
| "Fully secure" | "Passwords are hashed with argon2. There is no rate limiting on login yet." |
| "Simply run…", "Easily configure…" | "Run…", "Set…" |

Specific rules:

- A number appears only if it was measured, with enough context to repeat the measurement.
- State a limit as plainly as a feature.
- One term for one thing, throughout. Do not call it a "job" in one place and a "task" in another.
- Use the common word. "Use", not "leverage" or "utilise". "Start", not "initialise the bootstrapping process".
- No emoji as status markers, no exclamation marks, no "Congratulations!", no "🚀 Getting Started".
- No selling: no comparison with competitors unless it is a factual table the user asked for, no mission statement, no "we believe".
- No apology and no false modesty either. "Not done" is enough; "unfortunately we have not yet had the opportunity" is the same noise in the other direction.
- Short sentences. If a paragraph can lose a sentence without losing a fact, it loses the sentence.

Understatement is fine and usually more convincing. "Works" from someone who checks is worth more than "best-in-class" from anyone.

## Agent instruction files

`CLAUDE.md`, `AGENTS.md`, `.cursorrules` and similar are not part of this pass. They have a different reader and their own pass afterwards; see `references/agent-instructions.md`. During triage, leave them where they are and do not fold their content into the README.

## Commit messages

For the cleanup's own commits: one plain line saying what changed, a body only when the reason is not obvious.

    Remove unused export formats
    Call repository directly from handlers; delete service layer
    Replace six status documents with README

Not "Massive cleanup and simplification 🎉" and not a paragraph about how over-engineered it was. Do not rewrite earlier commit messages or history unless the user asks.
