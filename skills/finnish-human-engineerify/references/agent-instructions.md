# Agent instruction files

`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursorrules`, `.github/copilot-instructions.md`, rule files under `.claude/` or `.cursor/`, and the like. The survey lists the ones it finds. Read this before the agent-instructions pass.

The pass has two goals. Clean out the mess that has collected in these files. And make them teach every future session to build the way this skill cleans, so the mess does not come back. The second goal is the more valuable one: the cleanup lasts only as long as the next agent's habits allow.

Contents: a different reader · what mess looks like here · instructions that cause the mess · what belongs to the user · the shape · how to write a rule · several files · keeping it true

## A different reader

The README is for a person who infers, skims and asks a colleague. An agent does none of that:

- It starts every session knowing nothing about the project.
- It reads each line literally and gives each roughly the same weight.
- It will follow the file even when the file is out of date.
- Left alone, it adds rather than removes, keeps the old thing beside the new, and writes a document to show it worked.

So this file says things a README would never bother with: the exact command to run one test, that deleting code is normal work here, what "done" means, what to do when unsure. Being obvious is fine.

It is also read on every turn of every session, and each extra line weakens the others. So the rule is: obvious is welcome; untrue, repeated and decorative are not.

## What mess looks like here

- Project history, lists of completed tasks, session logs, "current focus" and "next steps" sections.
- Rules for problems that no longer exist, and rules naming files or commands that are gone.
- The same rule in three wordings, added in three sessions.
- Rules that contradict each other, or contradict what the code does.
- Shouting: capitals, "CRITICAL", "NEVER EVER", warning emoji. When ten rules shout, none stands out.
- Vague rules that change nothing: "write clean, maintainable code", "follow best practices".
- A persona: "You are a world-class senior engineer". It adds no fact and invites the overconfidence this skill removes.
- Large pasted copies of the README, the directory tree or API docs.
- Several agent files with drifting copies of the same content.

## Instructions that cause the mess

Look for these first. They are the source of what the other passes just cleaned up, and if they stay, it all grows back.

| Instruction found | What it produces | Replace with |
|---|---|---|
| "After each task, write a summary" or "keep STATUS.md / PROGRESS.md / a memory file up to date" | The pile of status documents | "Report in the conversation. Do not write status or summary files." |
| "Document every change in CHANGELOG.md" in a project with no releases | Invented history | Nothing, or "Update the README when behaviour changes." |
| "Never delete code" or "keep backward compatibility" in a project with no users | `_old`, `_v2`, shims, dead paths | "Change code in place and delete what you replace." |
| "Always add comprehensive error handling" | Swallowed errors, checks at every depth | "Validate input where it enters the system. Let other errors travel." |
| "Create an interface for every service" or "follow clean/hexagonal architecture" stated as a blanket rule | Layers and single-use abstractions | "Add an abstraction when a second real use appears." |
| "Aim for N % test coverage" | Tests of getters and mocks | "Test behaviour through the public surface." |
| "Make it production-ready and scalable" | Infrastructure nobody needs | Say what the project actually has to handle. |

List every rule you intend to remove or reverse in the plan, so the user's approval covers it.

## What belongs to the user

Some lines in these files are the user's own decisions: a code style, a branching habit, a library they want used, a thing they do not want touched. Keep their meaning even where you would have chosen otherwise, and only tidy the wording.

Signs a rule is the user's: it is specific to this project, it is written in a different voice from the generated text around it, it shows up in a commit by a human, or it states a preference rather than a generality.

When a user rule contradicts the code, the code shows what is actually done. Say so in the plan and ask which one is right. When a user rule is one of the mess-makers above, do not drop it silently: name it in the plan, explain what it produces, and propose the replacement.

## The shape

One file, in this order. Leave out a section that would be empty.

```markdown
# name

Two sentences: what this is and who uses it for what.
Status in one line: unreleased / released as X / in production at Y.

## Commands

    install:        ...
    build:          ...
    test:           ...
    one test:       ...
    lint / format:  ...
    run locally:    ...

## Where things are

    src/api/      HTTP handlers, one file per resource
    src/store/    database access
    tests/        tests, mirroring src/

## Conventions

The ones that are not visible from the code, each with its reason.

## How we build here

The rules from assets/agent-rules.md, adjusted to the project.

## Do not touch

Files, directories or behaviour that must not change without asking, and why.

## Done means

Build and tests pass. README updated if behaviour changed. Nothing left behind.
Say what you did not check.

## When unsure

Stop and ask. Do not guess and do not build both options.
```

Most projects fit on one or two screens. There is no line limit: every line should be a fact the agent needs or a rule with a reason, and the length is whatever that comes to.

## How to write a rule

- One rule per line, as a plain instruction.
- Give the reason when it is not obvious. A rule with a reason is followed more intelligently, and can be removed when the reason goes away. "Do not add dependencies without asking; each one is audited by hand."
- Be concrete. Not "handle errors properly" but "A failed upload is retried three times, then written to `failed.csv`. Do not catch anything else."
- Say what to do, and add the "do not" only where the wrong path is tempting.
- No capitals for emphasis. If one rule matters more than the rest, put it first and say why.
- Present tense, facts as they are now. No history.
- Every command has been run and works as written.
- No secrets, tokens or internal hostnames that should not be in the repository.

## Several files

When there is more than one agent file for the same directory, keep one as the source and reduce the others to a one-line pointer to it, using the tool's own include mechanism if it has one. Drifting copies are worse than a single file one tool reads less naturally.

Files in subdirectories should hold only what differs there. Delete those that repeat the root file.

Rule files, commands and skills under `.claude/`, `.cursor/` and similar get the same treatment as everything else: is it true, is it used, does it say something once.

## Keeping it true

Put this rule in the file itself, near the end:

    When a command, path or convention in this file changes, update this file in the same change.

It is the one piece of self-maintenance worth asking for, because a stale agent file misleads every later session.
