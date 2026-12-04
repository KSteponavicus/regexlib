"""Abstract syntax trees of regular expressions."""

from dataclasses import dataclass
from typing import assert_never


@dataclass(frozen=True)
class Epsilon:
    """The empty word."""


@dataclass(frozen=True)
class Char:
    """A single, given character."""

    char: str


@dataclass(frozen=True)
class AnyChar:
    """Any single character."""


@dataclass(frozen=True)
class Concat:
    left: "Regex"
    right: "Regex"


@dataclass(frozen=True)
class Alt:
    left: "Regex"
    right: "Regex"


@dataclass(frozen=True)
class Star:
    inner: "Regex"


type Regex = Epsilon | Char | AnyChar | Concat | Alt | Star

SPECIAL = "|*+?.()\\"


def pretty(r: Regex) -> str:
    """Fully parenthesized concrete syntax of r, which parse() reads back."""
    match r:
        case Epsilon():
            return "()"
        case Char(c):
            return "\\" + c if c in SPECIAL else c
        case AnyChar():
            return "."
        case Concat(left, right):
            return f"({pretty(left)}{pretty(right)})"
        case Alt(left, right):
            return f"({pretty(left)}|{pretty(right)})"
        case Star(inner):
            return f"({pretty(inner)})*"
        case _:
            assert_never(r)


def nullable(r: Regex) -> bool:
    """Whether the empty word belongs to L(r)."""
    match r:
        case Epsilon() | Star():
            return True
        case Char() | AnyChar():
            return False
        case Concat(left, right):
            return nullable(left) and nullable(right)
        case Alt(left, right):
            return nullable(left) or nullable(right)
        case _:
            assert_never(r)
