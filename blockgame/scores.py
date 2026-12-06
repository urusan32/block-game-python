"""High score list and its scores.txt storage."""

import re

MAX_ENTRIES = 10
_INITIALS = re.compile(r"[A-Z]{3}")


class Entry:
    __slots__ = ("initials", "score", "level")

    def __init__(self, initials, score, level):
        self.initials = initials
        self.score = score
        self.level = level

    def __eq__(self, other):
        return (self.initials, self.score, self.level) == (other.initials, other.score, other.level)

    def __repr__(self):
        return f"Entry({self.initials!r}, {self.score}, {self.level})"


def _parse_line(line):
    parts = line.split()
    if len(parts) != 3:
        return None
    initials, score, level = parts
    if not _INITIALS.fullmatch(initials) or not score.isdigit() or not level.isdigit():
        return None
    return Entry(initials, int(score), int(level))


class HighScores:
    def __init__(self, path, entries=None):
        self.path = path
        self.entries = entries or []

    @classmethod
    def load(cls, path):
        try:
            with open(path, encoding="utf-8") as f:
                lines = f.readlines()
        except (OSError, UnicodeDecodeError):
            return cls(path)
        entries = [e for e in (_parse_line(line) for line in lines) if e is not None]
        entries.sort(key=lambda e: e.score, reverse=True)  # stable: file order breaks ties
        return cls(path, entries[:MAX_ENTRIES])

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                for e in self.entries:
                    f.write(f"{e.initials} {e.score} {e.level}\n")
        except OSError:
            pass

    def qualifies(self, score):
        return len(self.entries) < MAX_ENTRIES or score > self.entries[-1].score

    def add(self, initials, score, level):
        """Insert a new entry below any equal scores. Returns its index, or None."""
        index = 0
        while index < len(self.entries) and self.entries[index].score >= score:
            index += 1
        if index >= MAX_ENTRIES:
            return None
        self.entries.insert(index, Entry(initials, score, level))
        del self.entries[MAX_ENTRIES:]
        return index
