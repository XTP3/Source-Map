#!/usr/bin/env python3
"""Local checks and opt-in edits for the Source Maps Markdown layout."""

import argparse
import difflib
import os
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path, PurePosixPath, PureWindowsPath
from urllib.parse import quote, unquote

BEGIN = "<!-- source-maps:table:begin -->"
END = "<!-- source-maps:table:end -->"
HEADER = "| Document | Read when |\n| --- | --- |"
NAV = Path(__file__).resolve().parents[1] / "assets" / "AGENTS.fragment.md"
LINK = re.compile(r"\[[^\]]*\]\((?:<([^>]+)>|([^)\s]+))(?:\s+\"[^\"]*\")?\)")
BULLET = re.compile(r"^\s*[-*+]\s+`([^`]+)`(?:\s|:|$)")
ROW = re.compile(r"^\s*\|\s*([^|]+?)\s*\|\s*(.*?)\s*\|\s*$")
POINTER = re.compile(r"Source Maps[/\\]INDEX\.md\b")


def read(path):
    return path.read_bytes().decode("utf-8")


def lines(text):
    """Ignore fenced examples when checking the document's actual routes."""
    fence = ""
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.lstrip()
        match = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence:
            if stripped.startswith(fence) and not stripped.rstrip(fence[0] + " \t"):
                fence = ""
        elif match:
            fence = match[1]
        else:
            yield number, line


def has_route(text):
    for _, line in lines(text):
        for link in LINK.finditer(line):
            target = unquote((link[1] or link[2]).split("#")[0])
            if target.replace("\\", "/").removeprefix("./") == "Source Maps/INDEX.md":
                return True
        plain = unquote(LINK.sub("", line))
        if re.search(r"(?<![\w/\\])(?:\.[/\\])?" + POINTER.pattern, plain):
            return True
    return False


def condition(text):
    for _, line in lines(text):
        if line.startswith("Read when "):
            return line[len("Read when "):].strip()
    return ""


def entry(line):
    """Accept both linked paths and the original backtick Map | Scope rows."""
    row = ROW.match(line)
    if not row:
        return None
    cell, scope = row.groups()
    link = LINK.fullmatch(cell)
    name = unquote((link[1] or link[2]).split("#")[0]) if link else cell.strip("`")
    if name.lower().endswith(".md"):
        return name.removeprefix("./").replace("\\", "/"), scope
    return None


def table(documents, owner, children):
    rows = [HEADER]
    for name in sorted(children):
        rel = PurePosixPath(name).relative_to(PurePosixPath(owner).parent).as_posix()
        trigger = condition(documents[name])
        if not trigger or "|" in trigger or any(c in rel for c in "|[]\n\r"):
            raise ValueError(f"{name}: need a safe path and a 'Read when ...' line without pipes")
        rows.append(f"| [{rel}]({quote(rel)}) | {trigger[0].upper() + trigger[1:]} |")
    return "\n".join(rows)


def replace_table(name, text, generated):
    if text.count(BEGIN) != 1 or text.count(END) != 1:
        raise ValueError(f"{name}: expected one pair of generated table markers")
    before, _, rest = text.partition(BEGIN)
    body, sep, after = rest.partition(END)
    if not sep or before.split("\n")[-1].strip() or after.split("\n")[0].strip():
        raise ValueError(f"{name}: misplaced generated table markers")
    actual = {line for _, line in lines(text)}
    if BEGIN not in actual or END not in actual:
        raise ValueError(f"{name}: table markers must be outside code fences")
    current = body.strip().splitlines()
    if current and (current[:2] != HEADER.splitlines()
                    or any(not entry(line) for line in current[2:])):
        raise ValueError(f"{name}: unexpected content inside generated table, review manually")
    newline = "\r\n" if "\r\n" in text else "\n"
    return before + BEGIN + newline + generated.replace("\n", newline) + newline + END + after


def load_documents(folder):
    docs = {}
    if folder.is_symlink() or folder.resolve() != folder:
        raise ValueError("Source Maps is a symlink, inspect it manually")
    if folder.exists() and not folder.is_dir():
        raise ValueError("Source Maps is not a directory")
    if not folder.exists():
        return docs
    if folder.name not in os.listdir(folder.parent):
        raise ValueError("Verify capitalization of Source Maps before continuing")

    def fail(error):
        raise error

    for directory, folders, files in os.walk(folder, onerror=fail):
        for name in folders + files:
            path = Path(directory) / name
            if path.is_symlink() or path.resolve() != path:
                raise ValueError(f"Inspect redirected path manually: {path}")
        for name in files:
            if name.lower() == "index.md" and name != "INDEX.md":
                raise ValueError(f"Verify capitalization of index: {name}")
            if name.lower().endswith(".md"):
                path = Path(directory) / name
                docs[path.relative_to(folder).as_posix()] = read(path)
    return docs


def ownership(docs):
    """A document belongs to the nearest ancestor index, never to itself."""
    indexes = {name for name in docs if PurePosixPath(name).name == "INDEX.md"}
    groups = {name: set() for name in sorted(indexes)}
    for name in docs:
        if name == "INDEX.md":
            continue
        for parent in PurePosixPath(name).parents:
            owner = (parent / "INDEX.md").as_posix()
            if owner != name and owner in groups:
                groups[owner].add(name)
                break
    return groups


def plan_init(root, agents, docs):
    changes = {}
    target = root / "AGENTS.md"
    if not has_route(agents):
        if "<!-- source-maps:" in agents:
            raise ValueError("Existing AGENTS.md section has no standard route. Review it manually.")
        prefix = agents or f"# {root.name}\n"
        newline = "\r\n" if "\r\n" in agents else "\n"
        gap = newline if prefix.endswith("\n") else newline * 2
        changes[target] = prefix + gap + read(NAV).replace("\r\n", "\n").replace("\n", newline)
    if "INDEX.md" not in docs:
        existing = ownership({**docs, "INDEX.md": ""})["INDEX.md"]
        generated = table(docs, "INDEX.md", existing)
        changes[root / "Source Maps" / "INDEX.md"] = (
            f"# Source Maps\n\n{BEGIN}\n{generated}\n{END}\n"
        )
    return changes


def plan_sync(folder, docs):
    if "INDEX.md" not in docs:
        raise ValueError("Missing Source Maps/INDEX.md. Initialize or repair the index first.")
    changes = {}
    for name, children in ownership(docs).items():
        old = docs[name]
        if BEGIN not in old and END not in old:
            print(f"Manual index, left intact: {name}")
            continue
        new = replace_table(name, old, table(docs, name, children))
        if old != new:
            changes[folder / name] = new
    return changes


def apply(root, changes, write, originals):
    if not changes:
        print("No generated changes.")
        return
    for path in sorted(changes, key=lambda p: -len(p.parts)):
        name = path.relative_to(root).as_posix()
        new = changes[path]
        if path.is_symlink() or path.resolve() != path:
            raise ValueError(f"Refusing redirected target: {name}")
        expected = originals.get(path)
        current = read(path) if path.exists() else None
        if expected != current:
            raise ValueError(f"{name} changed during the update. Review and retry.")
        old = expected or ""
        if not write:
            print("".join(difflib.unified_diff(
                old.splitlines(True), new.splitlines(True), name, name
            )))
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        if expected is None:
            with path.open("xb") as output:
                output.write(new.encode("utf-8"))
        else:
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
                tmp = Path(output.name)
            try:
                tmp.write_bytes(new.encode("utf-8"))
                tmp.chmod(path.stat().st_mode)
                if read(path) != old:
                    raise ValueError(f"{name} changed during the update. Review and retry.")
                tmp.replace(path)
            finally:
                tmp.unlink(missing_ok=True)
        print(f"Updated {name}")


def local_file(root, base, target):
    # A link may go up from a category into another directory in this checkout.
    if PureWindowsPath(target).drive or target.startswith(("/", "\\")):
        return False
    path = Path(os.path.normpath(base / target.replace("\\", "/")))
    if not path.is_relative_to(root) or not path.resolve().is_relative_to(root):
        return False
    if not path.is_file():
        return False
    # A spelling that only works on a case-insensitive checkout is not portable.
    if os.name == "nt" or sys.platform == "darwin":
        for part in path.relative_to(root).parts:
            if part not in os.listdir(root):
                return False
            root = root / part
    return True


def mapped_paths(name, text):
    legacy = "/" not in name and name != "INDEX.md"
    if legacy or (name.startswith("Features/") and not name.endswith("/INDEX.md")):
        for n, line in lines(text):
            match = BULLET.match(line)
            if match:
                yield n, match[1].replace("\\", "/")


def check(root, agents, docs):
    folder = root / "Source Maps"
    problems = []
    if not has_route(agents):
        problems.append("AGENTS.md: missing route to Source Maps/INDEX.md")
    for n, line in lines(agents):
        for link in LINK.finditer(line):
            target = unquote((link[1] or link[2]).split("#")[0]).removeprefix("./")
            if target.startswith("Source Maps/") and not local_file(root, root, target):
                problems.append(f"AGENTS.md:{n}: broken map link {target}")
    if "INDEX.md" not in docs:
        problems.append("Source Maps/INDEX.md: missing root index")
    for owner, expected in ownership(docs).items():
        text = docs[owner]
        seen = set()
        for n, line in lines(text):
            item = entry(line)
            if not item:
                continue
            rel, scope = item
            key = (PurePosixPath(owner).parent / rel).as_posix()
            if key in seen:
                problems.append(f"{owner}:{n}: duplicate entry {rel}")
            if not scope.strip():
                problems.append(f"{owner}:{n}: missing reading condition for {rel}")
            if key not in expected:
                reason = "wrong index or self-reference" if key in docs else "missing document"
                problems.append(f"{owner}:{n}: {reason} {rel}")
            seen.add(key)
        for missing in sorted(expected - seen):
            problems.append(f"{owner}: unindexed document {missing}")
        if BEGIN in text or END in text:
            try:
                if replace_table(owner, text, table(docs, owner, expected)) != text:
                    problems.append(f"{owner}: generated table is stale")
            except ValueError as error:
                problems.append(str(error))

    for name, text in sorted(docs.items()):
        base = (folder / name).parent
        for n, target in mapped_paths(name, text):
            if not local_file(root, root, target):
                problems.append(f"{name}:{n}: missing or out-of-scope source {target}")
        for n, line in lines(text):
            for link in LINK.finditer(line):
                raw = link[1] or link[2]
                if re.match(r"^(?:[a-zA-Z][\w+.-]*:|//|#)", raw):
                    continue
                target = unquote(raw.split("#")[0].split("?")[0])
                if target and not local_file(root, base, target):
                    problems.append(f"{name}:{n}: broken local link {target}")

    for problem in problems:
        print(problem)
    print(f"Checked {len(docs)} map documents including indexes. {len(problems)} issue(s).")
    return int(bool(problems))


def git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args], stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, check=False,
    )


def git_root(start):
    try:
        result = git(start, "rev-parse", "--show-toplevel")
    except FileNotFoundError:
        result = None
    if result and not result.returncode:
        top = Path(os.fsdecode(result.stdout.rstrip(b"\r\n"))).resolve()
        if not start.is_relative_to(top):
            raise ValueError("Git root does not contain the target directory")
        return top
    if any((p / ".git").exists() for p in (start, *start.parents)):
        raise ValueError("Cannot confirm Git root. Verify the checkout before continuing.")
    return None


def changes(root, docs, base):
    if git_root(root) != root:
        raise ValueError("changes needs a Git repository and a working Git executable")
    ref = base or "HEAD"
    lookup = git(root, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}")
    if lookup.returncode:
        if base or git(root, "symbolic-ref", "-q", "HEAD").returncode:
            raise ValueError(f"Cannot resolve Git baseline: {ref}")
        tracked = git(root, "ls-files", "-z", "--cached")
    else:
        commit = lookup.stdout.strip().decode("ascii")
        tracked = git(root, "diff", "--name-only", "-z", "--no-renames",
                      "--no-ext-diff", "--no-textconv", commit, "--")
    untracked = git(root, "ls-files", "-z", "--others", "--exclude-standard")
    if tracked.returncode or untracked.returncode:
        raise ValueError("Cannot read changed paths from Git")
    paths = {os.fsdecode(p) for p in (tracked.stdout + untracked.stdout).split(b"\0") if p}
    owners = defaultdict(set)
    for name, text in docs.items():
        for _, path in mapped_paths(name, text):
            owners[path.removeprefix("./")].add(name)
    for path in sorted(paths):
        if path == "AGENTS.md" or path.startswith("Source Maps/"):
            print(f"{path} -> verify routes")
        else:
            print(f"{path} -> {', '.join(sorted(owners[path])) or 'review relevance'}")
    if not paths:
        print("No changed paths.")


def stats(agents, docs):
    print("Lines\tChars\t~Tokens\tDocument")
    for name, text in [("AGENTS.md", agents), *sorted(
            docs.items(), key=lambda pair: (-len(pair[1]), pair[0]))]:
        print(f"{len(text.splitlines())}\t{len(text)}\t{(len(text) + 3) // 4}\t{name}")
    print("Token estimate uses four characters per token. Documents load selectively.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(),
                        help="Target project directory, resolves to Git root inside a checkout")
    commands = parser.add_subparsers(dest="command", required=True)
    for action in ("init", "sync"):
        cmd = commands.add_parser(action, help="Preview changes or apply with --write")
        cmd.add_argument("--write", action="store_true")
    commands.add_parser("check", help="Check index coverage and local paths")
    commands.add_parser("stats", help="Show per-document size estimates")
    commands.add_parser("changes", help="Review Git changes against mapped paths").add_argument(
        "--base", help="Commit or ref to compare with the working tree (default HEAD)")
    args = parser.parse_args(argv)
    try:
        start = args.root.resolve(strict=True)
        if not start.is_dir():
            raise ValueError("Expected a project directory")
        root = git_root(start) or start
        print(f"Project: {root}")
        folder = root / "Source Maps"
        docs = load_documents(folder)
        target = root / "AGENTS.md"
        if target.is_symlink():
            raise ValueError("AGENTS.md is a symlink. Inspect its target manually.")
        if target.exists() and not target.is_file():
            raise ValueError("AGENTS.md must be a regular file")
        if target.exists() and target.name not in os.listdir(root):
            raise ValueError("Verify capitalization of AGENTS.md before continuing")
        had_agents = target.is_file()
        agents = read(target) if had_agents else ""
        if args.command in ("init", "sync"):
            originals = {folder / name: text for name, text in docs.items()}
            if had_agents:
                originals[target] = agents
            plan = (plan_init(root, agents, docs) if args.command == "init"
                    else plan_sync(folder, docs))
            apply(root, plan, args.write, originals)
        elif args.command == "changes":
            changes(root, docs, args.base)
        elif args.command == "stats":
            stats(agents, docs)
        else:
            return check(root, agents, docs)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Source Maps: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
