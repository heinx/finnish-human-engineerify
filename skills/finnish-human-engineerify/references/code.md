# Code and architecture

How to decide what goes, what stays and what merges. Read this before the dead-code, honesty, structure, architecture, naming and test passes.

Contents: the one question · dead things · honesty · structure · architecture · protection or decoration · names and comments · tests · dependencies and tooling · proving something is unused

## The one question

For each part: what would a careful engineer, building this alone and knowing exactly what the program has to do today, have written here? Usually it is less. Sometimes it is the same. Occasionally it is more, because the agent skipped something real while building something impressive.

Agents over-build for understandable reasons. They add a layer because the pattern is common, keep the old path because deleting felt risky, and handle errors that cannot occur because handling looks careful. None of it was decided. Your job is to make the decisions that were skipped.

## Dead things

Typical leftovers:

- Functions, classes, exports, routes and CLI commands nothing calls.
- Two or three versions of the same thing: `parser.py`, `parser_v2.py`, `parser_new.py`, `enhanced_parser.py`. One is used. Find which, keep it, give it the plain name.
- Compatibility shims, deprecated aliases and "legacy" branches in a project that has never been released. There is nobody to be compatible with.
- Feature flags that are always on or always off.
- Config keys, environment variables and CLI options that nothing reads, or that are read and then ignored.
- Dependencies that are declared and never imported.
- CI jobs that run nothing useful, or the same thing twice.
- Commented-out code. Git has it.

## Honesty

This pass matters more than the others, because these are the places where the software says something untrue. A human reader trusts them and is misled.

- **Stubs that report success.** A function that logs "sent" and returns true without sending. Either implement it, or make it fail loudly with "not implemented", and say so in the README.
- **Fallbacks that invent data.** When the real call fails, the code returns sample values, a cached guess or an empty list that looks like a real answer. The caller cannot tell failure from success. Let it fail and report the failure.
- **Swallowed errors.** `catch` blocks that log and continue, or do nothing. Keep the ones that know how to recover. Remove the rest so the error reaches someone.
- **Tests that cannot fail.** Assertions on mocks the test itself set up, tests with no assertions, tests skipped "temporarily", expected values copied from the output.
- **Hard-coded results.** A special case that makes one test or demo input work.
- **"In a real implementation…"** A comment like this means the code is not a real implementation. Find out whether the feature is claimed anywhere.
- **Undisclosed behaviour.** Telemetry, network calls, update checks or data collection that the docs do not mention. Tell the user what you found. Defaults should be the safe choice, and anything the program sends out should be stated plainly where a user will see it.
- **Interfaces built to steer the user.** Pre-ticked consent, hidden opt-outs, invented urgency, a cancel path that is harder than the sign-up path. These are product decisions, so raise them with the user instead of silently changing them, but do raise them.

When something is unfinished, the honest fix is often small: one clear error at runtime, and one line under "Not done" in the README.

## Structure

Each of these stays only if it passes its test.

| Thing | Stays if | Otherwise |
|---|---|---|
| Layer (controller, service, manager, repository…) | It holds a decision: a rule, a transaction, a translation between models | Call the next layer directly and delete it |
| Interface, abstract class, protocol | Two real implementations, or a boundary replaced in tests (network, clock, filesystem, payment provider) | Use the concrete type |
| Factory, builder | Construction is hard or has variants | Call the constructor |
| Registry, plugin system, strategy map | More than one entry, and entries are added without touching the core | A function, or an `if` |
| Dependency injection container | The object graph is too large to wire by hand | Pass arguments |
| Event bus or queue inside one process | Sender and receiver must not know each other, or work must survive a restart | A function call |
| Wrapper around a library | It hides something awkward or pins down a narrower use | Use the library |
| Generic or type-parameterised helper | It is used with more than one type | Write it for the one type |
| DTO or mapper between identical shapes | The shapes differ, or must be free to differ because one side is public | Use one type |
| Config object with many options | The options are set somewhere | Constants, or nothing |
| Retry, circuit breaker, cache | The call crosses a network or is known to be slow, and someone measured or reasoned about it | A plain call |

How to collapse a layer safely: start from the outermost caller, replace the call with the body of the pass-through, run the tests, repeat inward. Delete the empty layer at the end. Do it one layer at a time, not all at once.

Merging duplicates: when three helpers format a date, pick the one with the best tests, move callers to it one at a time, delete the others. But if two pieces of code only look alike and change for different reasons, leave them apart. A shared function with a `mode` flag is worse than two honest functions.

Prefer what is already there. If the language, standard library or the framework in use does the job, use that instead of a home-grown version. This removes code and it also means the next developer already knows how it works.

File and directory layout: flatten directories that contain one file. Put things that change together next to each other. A newcomer should be able to guess the path of a thing from its name.

## Architecture

These change how the system is deployed and run, so they need the user's agreement. Propose them with what is gained and what it costs.

- **Several services where one would do.** Signs: they share a database, deploy together, are owned by the same person, and call each other synchronously for every request. A single process with modules gives the same separation without the network.
- **Infrastructure beyond the need.** Kubernetes manifests, Helm charts, Terraform and a compose file for something that runs as one process on one machine. A message broker for a job that runs once a day. A separate cache in front of a query that takes two milliseconds.
- **Several ways to do the same thing.** Two HTTP clients, two test frameworks, two build systems, two state stores. Pick the one most of the code uses.
- **A framework carrying a small load.** A full web framework for two endpoints, an ORM for three queries. Only worth changing if the saving is clear; replacing a working framework is itself a risk.

A good proposal names what would make the bigger design right: "Two services make sense once the import job needs to scale separately. Today both run on one instance." That shows the simpler design is a choice, and tells the user when to revisit it.

## Protection or decoration

The hardest judgement in the job. Both look like "extra code around the real code".

**Protection** stands at a boundary where the program does not control what arrives: HTTP handlers, file and message parsers, CLI arguments, environment variables, data from other systems, anything a user types. It checks, rejects clearly, and the rejection is tested. It also includes authorisation checks before an action, escaping before output, and limits on size and rate. Keep it. If it is missing at a boundary, say so in the report, even though adding code was not the request.

**Decoration** sits between internal functions: null checks on a value just constructed two lines up, type checks the type system already made, `try` around code that cannot throw, a default for a parameter every caller supplies, a validation repeated at three depths. Remove it. It hides the real checks among noise.

When unsure which one you are looking at, trace the value back. If it came from outside and has not been checked yet, the check is protection.

Do the same for accessibility in user interfaces. Labels, roles, focus order, keyboard handlers, text alternatives and reduced-motion handling are protection for a user you cannot see. When simplifying a component, check that every one of them survives.

## Names and comments

Names:

- Say what the thing is. `Invoice`, `parse_header`, `send_reminder`.
- Drop words that add nothing: Manager, Handler, Processor, Helper, Service, Engine, Core, Enhanced, Advanced, Smart, Unified, Base, Impl. Sometimes one of these is the accurate word. Usually removing it loses nothing.
- Drop history from names: `new_`, `_v2`, `_improved`, `_refactored`, `_fixed`. Once the old one is gone, the new one is just the thing.

Comments stay if they tell the reader something the code cannot: why this approach, what constraint forces it, what will break if it is changed. Remove:

- Comments that restate the line below.
- Comments that narrate an edit: "updated to use the new client", "fixed the bug where", "as requested".
- Section banners and decorative separators.
- Docstrings that repeat the signature in prose.
- Log lines and prints with emoji, banners and cheerful status. Keep logs that someone will search for when something breaks.

## Tests

Keep and, where needed, add tests that state what the program should do and would fail if it stopped doing it. Prefer a few tests through the public surface over many tests of internals; they survive restructuring.

Remove:

- Tests that assert on their own mocks.
- Tests of getters, constructors and constants.
- Tests of the framework or the language.
- Near-identical copies; make them one parameterised test if the cases matter.
- Tests of code that this cleanup deleted.

Deleting a test that checks real behaviour needs agreement, even when it is in the way. If a restructuring breaks a test, first work out whether the test was right.

Do not report coverage or test counts as an achievement. Say what is tested and what is not.

## Dependencies and tooling

- Remove dependencies nothing imports. For each small one that is used, ask whether ten lines of code would replace it; if so, that is often the better trade, because every dependency is something to update and to trust.
- One formatter, one linter, one test runner, with short configuration. Delete config for tools that are not used.
- CI: build, test, and whatever is actually released. Remove jobs that only produce badges.
- Version: a project with no releases is `0.1.0` or has no version. Not `2.0.0`.
- Scripts: keep the ones in the README. Delete one-off fixers and migrations that have already run.

## Proving something is unused

Before deleting code that might be reachable:

1. Search for the name across the repository, including config, templates, build files and strings. Reflection, dependency injection, route tables and serialisation call things by name.
2. Check whether it is exported from a published package or reachable from an API route, CLI command or scheduled job. If so, it is public surface.
3. Use the tooling the language has for it, when available: compiler warnings, linters for unused code, coverage from a real run.
4. Delete it and run the build and tests.

If steps 1 to 3 leave doubt and there are real users, leave it and list it in the report as "probably unused". Being wrong about dead code in a released library costs more than carrying forty lines.
