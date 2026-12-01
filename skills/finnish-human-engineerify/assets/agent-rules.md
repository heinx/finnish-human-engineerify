## How we build here

Build the smallest thing that does the job well, and describe it truthfully.

- Add a layer, interface, factory, config option, service or dependency only when something in the code today needs it. Not for later.
- Change code in place. Do not keep the old version beside the new one, and do not add compatibility code unless a released version needs it.
- Deleting is normal work here. Delete what you replace: files, functions, tests, config, dependencies. Leave no `_old`, `_v2`, `.bak` or one-off scripts.
- Do not write summary, status, plan, progress or report files into the repository. Report in the conversation.
- Human documentation is the README. Update it when behaviour changes. Describe the project as it is now, in the present tense, with no history and no roadmap.
- State only what you checked. No "production-ready", no "robust", no numbers nobody measured. Say plainly what is not done or not tested.
- Unfinished code fails loudly with "not implemented". No stubs that return success and no fallbacks that return invented data.
- Validate input where it enters the system, once. Let other errors reach something that can handle them.
- Keep accessibility, authorisation and input validation when simplifying.
- Comments explain why. They do not restate the code or narrate your edits.
- Tests check behaviour through the public surface. No tests of mocks.
- Use what the language, standard library and the framework already in the project provide before writing or adding something new.
- When unsure whether something is needed, leave it out and ask.
- Done means: build and tests pass, the README is still true, nothing is left behind, and you have said what you did not check.
- When a command, path or convention in this file changes, update this file in the same change.
