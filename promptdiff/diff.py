'''Semantic line comparison for prompt revisions.'''
from __future__ import annotations

import difflib
import re
from pathlib import Path
from typing import Iterable

CONSTRAINT_PATTERNS = (
    re.compile(r'\bmust\b'),
    re.compile(r'\bnever\b'),
    re.compile(r'\bdo not\b'),
    re.compile(r'\bonly\b'),
    re.compile(r'\bensure\b'),
    re.compile(r'\brequire(?:s|d)?\b'),
    re.compile(r'\bavoid\b'),
    re.compile(r'\balways\b'),
    re.compile(r'\bexactly\b'),
    re.compile(r'\bwithout\b'),
    re.compile(r'\bno\b'),
)

_BULLET_RE = re.compile(r'^\s*(?:[-*+]|\d+[.)])\s+')
_HEADING_RE = re.compile(r'^\s*#+\s*')


def normalize_line(line: str) -> str:
    text = line.strip()
    if not text:
        return ''
    text = _BULLET_RE.sub('', text)
    text = _HEADING_RE.sub('', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip().casefold()


def read_lines(path: str | Path) -> list[str]:
    raw = Path(path).read_text(encoding='utf-8')
    return [line.rstrip('\n') for line in raw.splitlines() if line.strip()]


def is_constraint(line: str) -> bool:
    lowered = line.casefold()
    return any(pattern.search(lowered) for pattern in CONSTRAINT_PATTERNS)


def _near_match(candidate: str, others: Iterable[str], cutoff: float = 0.82) -> bool:
    for other in others:
        if not other:
            continue
        if candidate == other:
            return True
        if difflib.SequenceMatcher(None, candidate, other).ratio() >= cutoff:
            return True
    return False


def compare_lines(old_lines: list[str], new_lines: list[str]) -> dict:
    old_canon = [normalize_line(line) for line in old_lines]
    new_canon = [normalize_line(line) for line in new_lines]
    matcher = difflib.SequenceMatcher(a=old_canon, b=new_canon, autojunk=False)
    removed = []
    added = []
    removed_constraints = []
    unchanged = 0
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            unchanged += i2 - i1
            continue
        if tag in ('delete', 'replace'):
            for line, canon in zip(old_lines[i1:i2], old_canon[i1:i2]):
                entry = {'line': line, 'constraint': is_constraint(line)}
                removed.append(entry)
                if entry['constraint'] and not _near_match(canon, new_canon):
                    removed_constraints.append(line)
        if tag in ('insert', 'replace'):
            for line in new_lines[j1:j2]:
                added.append({'line': line, 'constraint': is_constraint(line)})
    return {
        'removed': removed,
        'added': added,
        'removed_constraints': removed_constraints,
        'summary': {
            'removed': len(removed),
            'added': len(added),
            'removed_constraints': len(removed_constraints),
            'unchanged': unchanged,
        },
    }


def compare_files(old_path: str | Path, new_path: str | Path) -> dict:
    result = compare_lines(read_lines(old_path), read_lines(new_path))
    result['old'] = str(old_path)
    result['new'] = str(new_path)
    return result


def format_text(result: dict) -> str:
    lines = [f'--- {result.get("old", "old")}', f'+++ {result.get("new", "new")}']
    if not result['removed'] and not result['added']:
        lines.append('no line changes')
    for entry in result['removed']:
        if entry['line'] in result['removed_constraints']:
            lines.append(f'! removed constraint: {entry["line"]}')
        else:
            lines.append(f'- {entry["line"]}')
    for entry in result['added']:
        lines.append(f'+ {entry["line"]}')
    summary = result['summary']
    lines.append(
        f'{summary["removed"]} removed, {summary["added"]} added, '
        f'{summary["removed_constraints"]} constraint removed'
    )
    return '\n'.join(lines)
