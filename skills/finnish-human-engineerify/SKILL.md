---
name: finnish-human-engineerify
description: Clean up a software project that agentic development has left over-built. Collapses needless layers, abstractions and services, deletes dead code, stubs and scratch files, replaces sprawling Markdown with a short honest README, and rewrites agent instruction files (AGENTS.md, CLAUDE.md and the like) so later sessions keep building plainly, while keeping tests green and keeping real security, accessibility, performance and modularity. Named for the plain, honest, understated way a careful Finnish engineer would have built it. Use whenever the user asks to simplify, de-slop, de-bloat, humanize, tidy or "engineerify" a codebase, its docs or its agent instructions; complains about AI-generated mess, too many .md files, invented project history, over-engineering or hype; wants a fresh project to look fresh; or wants guardrails that stop an agent from making this mess while building. Also for docs-only cleanup and review-only reports.
---

# Finnish human engineerify

Take a project that agentic development has over-built and make it look like one careful engineer built it on purpose: few parts, each with a plain reason to exist, and documentation that says what is true and then stops.

"Finnish" names a temperament, not a language. The Finnish word for it is *asiallinen*: matter-of-fact, proper, to the point. Honest about what works and what does not. Exact where a number is given. Quiet where there is nothing to say. Keep the project's own language; do not translate anything, and do not add Finnish flavour to the output.

## What stays

Simplifying is not the same as removing. The things below are why the software is good, and several of them look like clutter to a hurried reader. Removing them is the main way this job goes wrong.

- **Behaviour.** What the program does for its users stays the same unless the user agrees to drop something.
- **Security at trust boundaries.** Validation of outside input, authentication, authorisation, escaping, secret handling, rate limits. A check between two internal functions that already trust each other can go. A check where data enters the system cannot.
- **Accessibility.** Labels, roles, focus handling, alt text, keyboard paths, contrast. It reads as verbosity and it is not.
- **Performance work that was measured.** A cache or index with a benchmark or a comment explaining the need stays. One added "for scalability" with no evidence is a candidate.
- **Modularity that carries meaning.** The goal is fewer concepts, not fewer files. One 3,000-line file is not simpler than six modules that each do one thing.
- **Public surface with real users.** API, CLI flags, config keys, file formats, database schemas.
- **Knowledge that lives nowhere else.** A reason for a decision, an operational gotcha, a fact about an external system.
- **Licences and attribution.**

When you cannot tell whether something belongs on this list, find out: look at who calls it, read the git log for the line, run the tests without it. Not knowing why something exists is a reason to look, not a reason to delete.

## Modes

Pick from what the user asked for.

- **Full cleanup** (default): the whole workflow below.
- **Docs only**: steps 1 to 3, then only the litter, documentation and agent-instructions passes.
- **Review only**: steps 1 and 2, changing nothing. The plan is the deliverable.
- **While building**: the project is still being developed and the user wants to keep it clean. Follow the rules in `assets/agent-rules.md` yourself, and put the project's agent instruction file in order as described in `references/agent-instructions.md`.

## Workflow

### 1. Survey, without changing anything

Run the survey script. It needs only Python and reads files; it changes nothing.

```
python3 <this skill's directory>/scripts/survey.py <project root>
```

It reports the project's real age, how much Markdown there is against how much code, history and hype wording, the state of agent instruction files, leftover files, abstractions that are used once, stub markers, and infrastructure and dependency counts. The numbers say where to look. They are not verdicts.

Then read enough of the code to write, for yourself, two sentences: what this program is, and who uses it for what. If you cannot write them, keep reading. Every later decision is measured against those two sentences, because "unnecessary" only means something relative to what the program is for.

Establish three facts before planning:

1. **Is the history real?** Compare the survey's age, tag and release information with what the docs claim. A project with a day of commits and no releases has no legacy, no migrations and no old way. A project with years of history and published versions does, and its upgrade notes may be the most useful document it has.
2. **Does anyone depend on it?** Published package, deployed service, other repositories importing it, an API with clients. This decides whether public surface can change.
3. **Does it work now?** Build it and run the tests. Write down the result, including failures. You need a baseline to know what you broke and what was already broken.

### 2. Plan, then agree how far to go

Sort what you found into three groups.

| Group | Examples |
|---|---|
| **Safe** | Scratch files, generated summaries and status documents, code proven unused, hype wording, comments that narrate edits, rewriting the README |
| **Judgement** | Collapsing pass-through layers, inlining single-use abstractions, removing config nobody sets, merging duplicate helpers, removing unused dependencies, removing compatibility code in a project that has no releases, rewriting agent instruction files |
| **Big** | Removing a feature, merging or removing services or infrastructure, changing public API, CLI, config or data formats, replacing a framework or dependency, deleting tests that check real behaviour, removing or reversing a rule the user wrote in an agent instruction file |

Plan the bold version. For each big item, propose the simplest design that does the job, and say what is gained, what it costs, and what would make the larger design right again. A timid plan that trims around a service nobody needs leaves the mess where it was.

Give the plan in the conversation as a short list: what, where, why, which group. Do not write it to a file in the repository. For a large codebase, plan and work one module or service at a time, starting with the one the user complains about most or the one the survey flags hardest.

Then ask once how to proceed. Use the question tool if there is one. Offer:

- **Bold** (recommend this). The user approves the plan as shown, big items included. Carry out all of it without stopping to ask again.
- **Careful.** Stop and offer choices before each big item, and at each judgement call where reasonable engineers would differ. For each choice give the options with their consequences, the one you recommend first, and "leave as is" always among them. Collect the questions for one pass and ask them together, so the user answers a handful at a time and not one per file.
- **Safe parts only.** Do the safe and judgement groups, leave the big items as proposals.

The user may also approve some big items and not others. Treat the rest as not approved.

Whatever was chosen, stop and ask when:

- you find something that is not in the plan and would remove capability or change public surface,
- a build or test fails after a change and you cannot explain why,
- the step reaches outside the working tree or cannot be undone: rewriting pushed history, deleting data, changing deployed infrastructure. These are confirmed one by one, every time.

Bold means fewer parts, not less protection. The "What stays" list holds in every mode, except for what the user explicitly agreed to drop.

If nobody is there to answer, do the safe and judgement groups and leave the big items as proposals in the report.

### 3. Put a safety net under the work

- Work on a new branch. Do not force-push and do not rewrite existing history.
- If the tests do not cover the code you are about to restructure, write a few tests that pin its current behaviour from the outside first. Without them you cannot claim that nothing changed.
- If there is no way to run the program at all, say so in the plan. Structural changes made without being able to run anything must be reported as unverified.

The safety net is what makes bold reasonable. Do not skip it to save time.

### 4. Clean, in passes, least risky first

One kind of change per commit, so each can be reviewed and reverted alone. Run the build and tests after each pass.

1. **Litter.** Backup files, one-off fix and debug scripts, session notes, phase reports, generated summaries, output logs, empty placeholder directories.
2. **Dead things.** Unused code, exports, config keys, feature flags, dependencies and CI jobs. Prove each is unused before deleting.
3. **Honesty.** Stubs that report success, fallbacks that return invented data, swallowed errors, tests that cannot fail, claims that nothing backs. Either make the thing true or make it say plainly that it is not done.
4. **Structure.** Collapse layers that only pass calls along, inline abstractions with one use, merge helpers that do the same job, replace home-grown machinery with what the language or framework already provides.
5. **Architecture.** The big items that were approved.
6. **Names and comments.** Names that say what the thing is. Comments that explain why, where the code cannot.
7. **Tests.** Keep tests of behaviour. Remove tests of mocks, of getters and of the framework.
8. **Documentation.** After the code, because it must describe what is now there.
9. **Agent instructions.** Last, because they must describe the final commands, layout and conventions, and because they are what keeps the next session from undoing the work.

Read `references/code.md` before passes 2 to 7. It has the test each kind of abstraction must pass to stay, the patterns agents typically leave behind, and how to tell real protection from decoration.

Read `references/docs.md` before passes 1 and 8. It has the triage for existing documents, the shape of the README, and the wording guide.

Read `references/agent-instructions.md` before pass 9. An agent file has a different reader from the README and needs to say more of the obvious. The reference covers what to cut, which existing instructions cause the mess in the first place, what to keep of the user's own rules, and the shape of the result.

### 5. Verify

- Build and tests give the same result as the baseline, or better. Any difference is explained.
- Run every command in the new README and in the agent instruction file, in order, as a newcomer would. A command that was not run is a guess.
- Run the survey again and compare with the first run.
- Read the final diff once, looking only for things that should have stayed: a validation, an aria attribute, an error that used to be reported.

### 6. Report

In the conversation, or in the pull request description. Not in a new file. Keep it short:

- What was removed, merged and rewritten, with before and after numbers from the survey.
- What was left alone on purpose, and why.
- What still needs the user's decision.
- What was not verified, and what would verify it.

The last two matter most. A report that only lists successes is the kind of document this skill exists to remove.

## What earns its place

The short version of `references/code.md`. Each part has to pass its test today, not in an imagined future.

- **A layer** holds a decision. If every method hands its arguments to the next layer unchanged, the layer is not there.
- **An interface or abstract class** has two real implementations, or stands at a boundary you must replace in tests, such as the network or the clock.
- **A factory, builder, registry or plugin system** has more than one thing to build, register or plug in.
- **A config option** is set to something other than its default somewhere, or a real deployment needs it to be.
- **A service boundary** exists because the parts deploy, scale, fail or are owned separately. Otherwise it is a module with a network call in it.
- **A dependency** does something that would take real work to write and maintain. Each one is also something to patch and to trust.
- **An error handler** knows what to do about the error. If it does not, let the error travel to something that does.
- **A document** has a reader who needs it and facts that are true.
- **A line in an agent instruction file** is a fact the agent needs or a rule with a reason.

The opposite mistake is also a mistake. Do not merge two things that merely look alike into one function with flags, and do not compress clear code into clever code. Three plain similar lines are better than one abstraction that needs explaining.

## When to stop

Stop when a developer new to the project can read the README in two minutes, have it running in five, and find where a thing lives by guessing, and when a fresh agent session given only the agent instruction file would build, test and extend the project without recreating what was removed. Past that point further tidying is taste, and taste is the user's.

## Do not make new mess

- No cleanup report, plan, summary or changelog file in the repository.
- No new abstraction introduced to tidy the old ones.
- No rewrite from scratch, even in bold. Change what is there, in steps that each leave it working.
- No trace of the cleanup in the result. Comments and docs describe the code as it is, not what it used to be. Commit messages say what changed in one plain line.
- No new claims. Do not call the result clean, simple or maintainable in the README. If it is, the reader will notice.
