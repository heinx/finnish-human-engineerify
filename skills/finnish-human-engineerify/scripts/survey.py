#!/usr/bin/env python3
"""Read-only survey of a project: how much mess is there, and where.

Usage: python3 survey.py [project root]

Prints a short plain-text report. Standard library only. Changes nothing.
The numbers are hints for where to look, not verdicts.
"""

import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

SKIP_DIRS = {
    ".git", "node_modules", "target", "build", "dist", "out", ".venv", "venv",
    "__pycache__", "vendor", ".gradle", ".idea", ".next", "coverage", ".tox",
    "Pods", "DerivedData", ".terraform",
}
DOC_EXT = {".md", ".mdx", ".rst", ".adoc"}
CODE_EXT = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".kt", ".kts", ".swift",
    ".go", ".rs", ".c", ".h", ".cc", ".cpp", ".hpp", ".cs", ".rb", ".php",
    ".scala", ".sh", ".sql", ".html", ".css", ".scss", ".vue", ".svelte",
}
KNOWN_DOCS = {
    "readme", "license", "licence", "changelog", "contributing", "security",
    "code_of_conduct", "notice",
}
AGENT_FILES = {
    "claude.md", "claude.local.md", "agents.md", "gemini.md", ".cursorrules",
    ".windsurfrules", ".clinerules", "copilot-instructions.md",
}
AGENT_DIRS = {".claude", ".cursor", ".windsurf", ".clinerules", ".roo"}
MAX_BYTES = 1_000_000

SHOUTING = re.compile(r"\b(MUST|NEVER|ALWAYS|CRITICAL|IMPORTANT|MANDATORY|REQUIRED|DO NOT)\b")
MESS_MAKERS = re.compile(
    r"(after (?:each|every|completing) \w+|"
    r"(?:update|maintain|write|create|keep) (?:a |an |the )?[\w./-]*"
    r"(?:summary|status|progress|changelog|memory|log|report|notes)|"
    r"backwards?[- ]compat\w*|never (?:delete|remove)|comprehensive)",
    re.I,
)

HISTORY = re.compile(
    r"\b(legacy|deprecated|migrat(?:e[ds]?|ion|ing)|backwards?[- ]compat\w*|"
    r"previously|formerly|no longer|(?:old|new) (?:way|approach|system|"
    r"implementation|architecture|design)|phase \d+|v\d+ (?:api|architecture|design))\b",
    re.I,
)
HYPE = re.compile(
    r"\b(production[- ]ready|enterprise[- ]grade|robust|comprehensive|"
    r"seamless(?:ly)?|blazing(?:ly)?|world[- ]class|cutting[- ]edge|"
    r"state[- ]of[- ]the[- ]art|powerful|revolutionary|best[- ]in[- ]class|"
    r"battle[- ]tested|bulletproof|rock[- ]solid|next[- ]gen(?:eration)?|"
    r"fully (?:tested|implemented|functional|complete|secure))\b",
    re.I,
)
STATUS = re.compile(r"[✅🚀🎉✨🔥💯]|\b(?:COMPLETED?|DONE|IMPLEMENTED|SUCCESS)\b")
NOTES_DOC = re.compile(
    r"(summary|report|status|progress|handoff|session|notes|phase[-_ ]?\d|"
    r"complete|implementation|migration|refactor|changes|todo|roadmap|plan|"
    r"analysis|audit|review|checklist|fixes|improvements)",
    re.I,
)
LEFTOVER = re.compile(
    r"(\.(bak|orig|old|tmp|rej)$)|"
    r"([-_.](old|new|backup|bak|copy|final|v\d+|enhanced|improved|fixed|refactored|temp|tmp)$)|"
    r"(^(fix|debug|scratch|tmp|temp|test_manual|quick|try)[-_])",
    re.I,
)
ROLE_WORDS = {
    "manager", "factory", "provider", "adapter", "wrapper", "helper", "helpers",
    "orchestrator", "coordinator", "processor", "registry", "strategy",
    "facade", "impl", "abstract", "base", "util", "utils",
}
ABSTRACTION = re.compile(
    r"^\s*(?:(?:export|public|internal|private|protected|open|sealed)\s+)*"
    r"(?:abstract\s+class|interface|protocol|trait)\s+([A-Z]\w+)"
    r"|^\s*type\s+([A-Z]\w+)\s+interface\b"
    r"|^class\s+(\w+)\([^)]*\b(?:ABC|Protocol)\b[^)]*\)",
    re.M,
)
UNFINISHED = re.compile(
    r"\b(TODO|FIXME|HACK|XXX)\b|"
    r"(placeholder|not (?:yet )?implemented|mock data|dummy data|simulat(?:e|ed|ion)|"
    r"in a real (?:implementation|system|app\w*)|in production,? (?:this|you|we) would|"
    r"for now|hard-?coded|stub(?:bed)?)",
    re.I,
)


def git(root, *args):
    try:
        out = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True, text=True, timeout=60,
        )
        return out.stdout if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def list_files(root):
    listed = git(root, "ls-files", "-co", "--exclude-standard", "-z")
    if listed:
        paths = [Path(p) for p in listed.split("\0") if p]
    else:
        paths = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for name in filenames:
                paths.append(Path(dirpath, name).relative_to(root))
    return sorted(
        p for p in paths
        if not SKIP_DIRS.intersection(p.parts) and (root / p).is_file()
    )


def read(path):
    try:
        if path.stat().st_size > MAX_BYTES:
            return ""
        data = path.read_bytes()
    except OSError:
        return ""
    if b"\0" in data:
        return ""
    return data.decode("utf-8", errors="replace")


def lines(text):
    return text.count("\n") + (1 if text and not text.endswith("\n") else 0)


def heading(title):
    print(f"\n{title}\n{'-' * len(title)}")


def top(counter, n, fmt="  {count:>6}  {name}"):
    for name, count in counter.most_common(n):
        print(fmt.format(count=count, name=name))
    rest = len(counter) - n
    if rest > 0:
        print(f"          … and {rest} more")


def report_age(root):
    heading("Project age")
    dates = git(root, "log", "--format=%aI").split()
    if not dates:
        print("  No git history found. Ask the user how old the project is.")
        return
    first = datetime.fromisoformat(dates[-1])
    age = datetime.now(timezone.utc) - first
    authors = set(git(root, "log", "--format=%aN").splitlines())
    tags = git(root, "tag").split()
    how_old = f"{age.days} days" if age.days >= 2 else f"{int(age.total_seconds() // 3600)} hours"
    print(f"  First commit   {first.date()}  ({how_old} ago)")
    print(f"  Commits        {len(dates)}")
    print(f"  Authors        {len(authors)}")
    print(f"  Tags           {len(tags)}")
    if age.days < 30 and not tags:
        print("  Young and unreleased: talk of legacy, migrations and old ways is")
        print("  probably invented, and compatibility code has nobody to be compatible with.")


def report_docs(root, docs, code_lines):
    heading("Documentation")
    sizes = Counter({str(p): lines(text) for p, text in docs.items()})
    total = sum(sizes.values())
    print(f"  {len(docs)} files, {total} lines; code is {code_lines} lines")
    if code_lines:
        print(f"  {total / code_lines:.2f} lines of documentation per line of code")
    if sizes:
        print("  Largest:")
        top(sizes, 10)

    notes = [str(p) for p in docs if p.stem.lower() not in KNOWN_DOCS and NOTES_DOC.search(p.stem)]
    if notes:
        print(f"  Named like working notes ({len(notes)}):")
        for name in notes[:15]:
            print(f"          {name}")
        if len(notes) > 15:
            print(f"          … and {len(notes) - 15} more")

    for title, pattern in (
        ("History wording (legacy, migrated, old way, phase N…)", HISTORY),
        ("Hype wording (production-ready, robust, seamless…)", HYPE),
        ("Status markers (emoji, COMPLETE, DONE…)", STATUS),
    ):
        hits = Counter({str(p): len(pattern.findall(t)) for p, t in docs.items()})
        hits = +hits  # drop zeros
        print(f"  {title}: {sum(hits.values())}")
        top(hits, 5)


def report_leftovers(files):
    found = [str(p) for p in files if LEFTOVER.search(p.name) or LEFTOVER.search(p.stem)]
    heading("Leftover-looking files")
    if not found:
        print("  None by name.")
    for name in found[:25]:
        print(f"  {name}")
    if len(found) > 25:
        print(f"  … and {len(found) - 25} more")


def report_code(code):
    heading("Code")
    by_ext = Counter()
    for p, text in code.items():
        by_ext[p.suffix] += lines(text)
    print(f"  {len(code)} files, {sum(by_ext.values())} lines")
    top(by_ext, 8)
    if code:
        deepest = max(code, key=lambda p: len(p.parts))
        print(f"  Deepest path ({len(deepest.parts) - 1} directories): {deepest}")

    roles = Counter()
    with_role = 0
    for p in code:
        words = re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])", p.stem)
        found = {w.lower() for w in words} & ROLE_WORDS
        roles.update(found)
        with_role += bool(found)
    if roles:
        print(f"  Files with role words in the name: {with_role} of {len(code)}")
        top(roles, 8)

    declared = {}
    words_in = {}
    for p, text in code.items():
        words_in[p] = set(re.findall(r"[A-Za-z_]\w+", text))
        for match in ABSTRACTION.finditer(text):
            name = next(g for g in match.groups() if g)
            declared.setdefault(name, p)
    lonely = sorted(
        (name, where) for name, where in declared.items()
        if sum(name in words for words in words_in.values()) <= 2
    )
    print(f"  Interfaces and abstract types: {len(declared)}; named in at most two files: {len(lonely)}")
    for name, where in lonely[:20]:
        print(f"          {name}  ({where})")
    if len(lonely) > 20:
        print(f"          … and {len(lonely) - 20} more")


def report_unfinished(code):
    heading("Unfinished or pretend code")
    hits = []
    for p, text in code.items():
        for number, line in enumerate(text.splitlines(), 1):
            if UNFINISHED.search(line):
                hits.append(f"{p}:{number}: {line.strip()[:90]}")
    print(f"  {len(hits)} lines mention TODO, placeholder, mock data, 'for now' and similar")
    for hit in hits[:20]:
        print(f"  {hit}")
    if len(hits) > 20:
        print(f"  … and {len(hits) - 20} more")


def count_dependencies(root, path):
    text = read(root / path)
    name = path.name
    if name == "package.json":
        try:
            data = json.loads(text)
        except ValueError:
            return None
        return sum(len(data.get(k) or {}) for k in ("dependencies", "devDependencies"))
    if name == "pom.xml":
        return text.count("<dependency>")
    if name.startswith("requirements") and name.endswith(".txt"):
        return sum(1 for l in text.splitlines() if l.strip() and not l.lstrip().startswith(("#", "-")))
    if name in ("build.gradle", "build.gradle.kts"):
        return len(re.findall(r"^\s*(?:implementation|api|compileOnly|runtimeOnly|testImplementation)\b", text, re.M))
    if name == "go.mod":
        return len(re.findall(r"^\s*(?:require\s+)?[\w.-]+\.[\w./-]+\s+v\d", text, re.M))
    if name == "Package.swift":
        return text.count(".package(")
    if name in ("pyproject.toml", "Cargo.toml"):
        try:
            import tomllib
            data = tomllib.loads(text)
        except (ImportError, ValueError):
            return None
        if name == "Cargo.toml":
            return sum(len(data.get(k) or {}) for k in ("dependencies", "dev-dependencies"))
        project = data.get("project") or {}
        optional = project.get("optional-dependencies") or {}
        poetry = (data.get("tool") or {}).get("poetry") or {}
        return (
            len(project.get("dependencies") or [])
            + sum(len(v) for v in optional.values())
            + len(poetry.get("dependencies") or {})
        )
    return None


def report_infra_and_dependencies(root, files):
    heading("Infrastructure and dependencies")
    infra = Counter()
    for p in files:
        name, parts = p.name.lower(), [part.lower() for part in p.parts]
        if name.startswith("dockerfile"):
            infra["Dockerfile"] += 1
        elif re.match(r"(docker-)?compose.*\.ya?ml$", name):
            infra["compose file"] += 1
        elif ".github" in parts and "workflows" in parts:
            infra["GitHub workflow"] += 1
        elif name in (".gitlab-ci.yml", "jenkinsfile"):
            infra["other CI"] += 1
        elif p.suffix == ".tf":
            infra["Terraform file"] += 1
        elif name == "chart.yaml":
            infra["Helm chart"] += 1
        elif {"k8s", "kubernetes", "manifests"}.intersection(parts) and p.suffix in (".yml", ".yaml"):
            infra["Kubernetes manifest"] += 1
        elif name in ("serverless.yml", "cdk.json", "template.yaml"):
            infra["serverless or CDK"] += 1
    if infra:
        top(infra, 10)
    else:
        print("  No deployment or CI files found.")
    for p in files:
        count = count_dependencies(root, p)
        if count is not None:
            print(f"  {count:>6}  dependencies declared in {p}")


def is_agent_file(path):
    parts = {part.lower() for part in path.parts}
    return (
        path.name.lower() in AGENT_FILES
        or (bool(AGENT_DIRS & parts) and path.suffix.lower() in {".md", ".mdc", ".txt"})
        or {".github", "instructions"} <= parts
    )


def report_agent_files(agent):
    heading("Agent instruction files")
    if not agent:
        print("  None found.")
        return
    print(f"  {len(agent)} files, {sum(lines(t) for t in agent.values())} lines")
    print("   lines  shouted  history  mess-makers")
    for p, text in sorted(agent.items(), key=lambda item: -lines(item[1])):
        print(
            f"  {lines(text):>6}  {len(SHOUTING.findall(text)):>7}  "
            f"{len(HISTORY.findall(text)):>7}  {len(MESS_MAKERS.findall(text)):>11}  {p}"
        )
    print("  shouted: MUST, NEVER, CRITICAL… in capitals. mess-makers: instructions")
    print("  like 'after each task update STATUS.md' or 'keep backward compatibility'.")
    for p, text in agent.items():
        for number, line in enumerate(text.splitlines(), 1):
            if MESS_MAKERS.search(line):
                print(f"  {p}:{number}: {line.strip()[:90]}")


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    if not root.is_dir():
        sys.exit(f"Not a directory: {root}")
    files = list_files(root)
    agent = {p: read(root / p) for p in files if is_agent_file(p)}
    docs = {
        p: read(root / p) for p in files
        if p.suffix.lower() in DOC_EXT and p not in agent
    }
    code = {p: read(root / p) for p in files if p.suffix.lower() in CODE_EXT}
    code_lines = sum(lines(t) for t in code.values())

    print(f"Survey of {root}")
    report_age(root)
    report_docs(root, docs, code_lines)
    report_agent_files(agent)
    report_leftovers(files)
    report_code(code)
    report_unfinished(code)
    report_infra_and_dependencies(root, files)
    print("\nThese are hints. Read the code before deciding anything.")


if __name__ == "__main__":
    main()
