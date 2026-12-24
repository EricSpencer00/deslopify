#!/usr/bin/env python3
"""Find AI-writing and default-design habits in drafts (stdlib only).

Findings are prompts to review a passage, never a verdict on who wrote it.
Exit status: 0 nothing at or above --fail-on, 1 findings, 2 usage or input error.
"""
from __future__ import annotations

import argparse
import difflib
import json
from pathlib import Path
import re
import sys

import rules as rulebook

CHECKS = rulebook.SKILL / "lint" / "checks.json"
SEVERITIES = ("info", "warn", "error")
MARKUP = {".html", ".htm", ".vue", ".svelte", ".astro", ".xml"}
STYLES = {".css", ".scss", ".less"}
CODE = {".jsx", ".tsx", ".js", ".ts"}
PROSE = {"", ".md", ".mdx", ".txt", ".eml", ".rst"}
KINDS = ("prose", "markup", "style", "code")


# Matched text excludes the indentation or list marker before it.
SENTENCE_START = (r"(?:^[ \t]*(?:(?:[-*+]|\d+\.)[ \t]+)?|(?<=[.!?] )|(?<=[.!?]\n))")


def load_checks(path: Path = CHECKS) -> list[dict]:
    checks = json.loads(path.read_text(encoding="utf-8"))
    for check in checks:
        flags = re.MULTILINE | (re.IGNORECASE if check["target"] == "prose" or "i" in check.get("flags", "") else 0)
        pattern = check["pattern"]
        if check["target"] == "prose":
            # Let a phrase wrap onto the next line, but not cross a blank line.
            pattern = re.sub(r" (?![?*+{])(?![^\[\]]*(?<!\\)\])", r"(?:[ \\t]+|[ \\t]*\\n[ \\t]*(?!\\n))", pattern)
        # A leading "^^" means: at the start of a sentence, line, or list item.
        if pattern.startswith("^^"):
            pattern = f"{SENTENCE_START}(?P<hit>{pattern[2:]})"
        check["regex"] = re.compile(pattern, flags)
    return checks


def kind_of(path: str) -> str:
    suffix = Path(path).suffix.lower()
    if suffix in MARKUP:
        return "markup"
    if suffix in STYLES:
        return "style"
    return "code" if suffix in CODE else "prose"


def blank(text: str, pattern: str, flags: int = 0) -> str:
    """Replace matches with spaces so offsets and line numbers stay the same."""
    return re.sub(pattern, lambda m: re.sub(r"[^\n]", " ", m[0]), text, flags=flags)


def views(text: str, kind: str) -> dict[str, str]:
    """The text each kind of check is allowed to see."""
    raw = text.replace("’", "'")
    if kind == "prose":
        raw = blank(raw, r"^[ \t]*(```|~~~)[^\n]*\n.*?(?:^[ \t]*\1[ \t]*$|\Z)", re.M | re.S)
        raw = blank(raw, r"`[^`\n]+`")
        raw = blank(raw, r"^[ \t]*>[^\n]*", re.M)  # quotations are someone else's words
    else:
        raw = blank(raw, r"<!--(?!\s*deslopify).*?-->|/\*.*?\*/", re.S)
    prose = raw
    if kind == "markup":
        # Struck-through and quoted material is shown on purpose.
        prose = blank(prose, r"<(script|style|del|code|pre|blockquote)\b.*?</\1\s*>", re.S | re.I)
        prose = blank(prose, r"<[^>]*>")
    elif kind == "style":
        prose = blank(prose, r"(?s).+")
    prose = blank(prose, r"https?://[^\s)\]>\"']+")
    return {"prose": prose, "raw": raw, "design": raw}


def suppressed(text: str) -> dict[int, set[str]]:
    """Line -> disabled check IDs ({'*'} for all), from deslopify-ignore comments."""
    lines: dict[int, set[str]] = {}
    for number, line in enumerate(text.split("\n"), 1):
        found = re.search(r"deslopify-ignore(-next-line)?(?:[ \t]+([a-z0-9, -]+?))?[ \t]*(?:-->|\*/|\}|$)", line)
        if found:
            names = set(re.findall(r"[a-z0-9-]+", found[2] or "")) - {"--"} or {"*"}
            lines.setdefault(number + bool(found[1]), set()).update(names)
    return lines


def scan(text: str, kind: str = "prose", checks: list[dict] | None = None) -> list[dict]:
    checks = load_checks() if checks is None else checks
    seen = views(text, kind)
    ignored = suppressed(text)
    findings = []
    for check in checks:
        target = seen[check["target"]]
        matches = check["regex"].finditer(target)
        for match in matches:
            start, end = match.span("hit") if "hit" in match.re.groupindex else match.span()
            # Trailing space may really be blanked markup, which is not part of the phrase.
            end = start + len(target[start:end].rstrip(" \t"))
            line = text.count("\n", 0, start) + 1
            if ignored.get(line, set()) & {"*", check["id"]}:
                continue
            findings.append({
                "check": check["id"], "rule": check["rule"], "severity": check["severity"],
                "line": line, "column": start - text.rfind("\n", 0, start), "start": start, "end": end,
                "match": " ".join(text[start:end].split()), "message": check["message"],
                # False when the phrase runs through markup that a fix must not delete.
                "contiguous": target[start:end] == text[start:end].replace("’", "'"),
            })
    return sorted(findings, key=lambda f: (f["start"], f["check"]))


def fix(text: str, kind: str = "prose", checks: list[dict] | None = None) -> str:
    """Apply only deletions that checks.json marks safe. Everything else needs a person."""
    checks = load_checks() if checks is None else checks
    # In source code and stylesheets a "phrase" may be data, so only raw leftovers are removed.
    fixable = {c["id"]: c["fix"] for c in checks
               if "fix" in c and (kind in ("prose", "markup") or c["target"] == "raw")}
    found = [f for f in scan(text, kind, checks) if f["check"] in fixable and f["contiguous"]]
    for finding in reversed(found):
        start, end = finding["start"], finding["end"]
        head, tail = text[:start], text[end:]
        if finding["check"] in ("citation-token", "tracking-param"):
            text = head + fixable[finding["check"]] + tail
            continue
        line_start = not head.rsplit("\n", 1)[-1].strip()
        if line_start and (not tail or tail.startswith("\n")):
            head = head.rstrip(" \t")
            tail = tail.lstrip("\n") if not head or head.endswith("\n\n") else tail
        elif not tail or tail.startswith("\n"):
            head = head.rstrip(" \t")
        else:
            tail = tail.lstrip(" \t")
            previous = head.rstrip()
            if re.match(r"[a-z]+\b", tail) and (not previous or previous[-1] in ".!?:" or line_start):
                tail = tail[0].upper() + tail[1:]
        text = head + tail
    return text


def read_inputs(paths: list[str]):
    for name in paths or ["-"]:
        if name == "-":
            yield "<stdin>", None, sys.stdin.read()
            continue
        path = Path(name)
        if path.is_dir():
            wanted = MARKUP | STYLES | CODE | PROSE - {""}
            skip = {"node_modules", "_site", "dist", "build", "__pycache__"}
            for child in sorted(path.rglob("*")):
                parts = child.relative_to(path).parts
                if (child.is_file() and child.suffix.lower() in wanted and not skip & set(parts)
                        and not any(p.startswith(".") for p in parts)):
                    yield str(child), child, child.read_bytes().decode("utf-8")
        else:
            yield name, path, path.read_bytes().decode("utf-8")


def command_check(args, checks) -> int:
    threshold = SEVERITIES.index(args.fail_on)
    report = []
    for name, _, text in read_inputs(args.paths):
        for finding in scan(text, args.type or kind_of(name), checks):
            report.append({"path": name, **{k: v for k, v in finding.items() if k not in ("start", "end", "contiguous")}})
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for f in report:
            print(f"{f['path']}:{f['line']}:{f['column']}: {f['severity']} [{f['check']}] "
                  f"“{f['match']}” — {f['message']}")
        counts = ", ".join(f"{sum(f['severity'] == s for f in report)} {s}" for s in reversed(SEVERITIES))
        print(f"{len(report)} finding(s): {counts}", file=sys.stderr)
    return int(any(SEVERITIES.index(f["severity"]) >= threshold for f in report))


def command_fix(args, checks) -> int:
    inputs = list(read_inputs(args.paths))
    if not (args.write or args.diff) and len(inputs) != 1:
        print("fix prints one document; use --diff or --write for several.", file=sys.stderr)
        return 2
    for name, path, text in inputs:
        result = fix(text, args.type or kind_of(name), checks)
        if args.diff:
            sys.stdout.writelines(difflib.unified_diff(
                text.splitlines(True), result.splitlines(True), name, f"{name} (fixed)"))
        elif not args.write:
            sys.stdout.write(result)
        if args.write and result != text:
            if path is None:
                print("--write needs a file, not stdin.", file=sys.stderr)
                return 2
            path.write_bytes(result.encode("utf-8"))
            print(f"fixed: {name}", file=sys.stderr)
    return 0


def command_explain(args, checks) -> int:
    records = {r["id"]: r for r in rulebook.load_rules()}
    check = next((c for c in checks if c["id"] == args.id), None)
    rule = records.get(check["rule"] if check else args.id)
    if not rule:
        print(f"Unknown check or rule ID: {args.id}", file=sys.stderr)
        return 2
    if check:
        print(f"Check {check['id']} ({check['severity']}): {check['message']}\n")
    print(rulebook.render_rule(rule))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="deslopify", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (("check", "report findings"), ("fix", "apply the safe deletions")):
        sub = commands.add_parser(name, help=text)
        sub.add_argument("paths", nargs="*", help="files or folders; - or nothing reads stdin")
        sub.add_argument("--type", choices=KINDS, help="override detection by file extension")
    check = commands.choices["check"]
    check.add_argument("--fail-on", choices=SEVERITIES, default="warn", help="default: warn")
    check.add_argument("--format", choices=("text", "json"), default="text")
    fixer = commands.choices["fix"]
    fixer.add_argument("--diff", action="store_true", help="show changes as a unified diff")
    fixer.add_argument("--write", action="store_true", help="edit files in place")
    explain = commands.add_parser("explain", help="show the rule behind a check or rule ID")
    explain.add_argument("id")
    args = parser.parse_args(argv)
    try:
        return {"check": command_check, "fix": command_fix, "explain": command_explain}[args.command](args, load_checks())
    except (OSError, UnicodeDecodeError, ValueError) as error:
        print(f"deslopify: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
