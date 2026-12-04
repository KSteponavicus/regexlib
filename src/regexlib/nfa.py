"""Nondeterministic finite automata without epsilon-transitions (SPEC.md)."""

from dataclasses import dataclass
from typing import Never, assert_never

from regexlib.ast import Alt, AnyChar, Char, Concat, Epsilon, Regex, Star

type Label = Char | AnyChar  # a transition reads one given character, or any


@dataclass(frozen=True)
class NFA:
    states: frozenset[int]
    initial: frozenset[int]  # several initial states are allowed
    accepting: frozenset[int]
    transitions: frozenset[tuple[int, Label, int]]  # (source, label, target)


def _reads(label: Label, c: str) -> bool:
    """Whether a transition with this label can read the character c."""
    match label:
        case Char(char):
            return char == c
        case AnyChar():
            return True
        case _:
            assert_never(label)


def accepts(n: NFA, w: str) -> bool:
    """Whether the NFA n accepts the word w."""
    current = n.initial  # the states reachable after the characters read so far
    for c in w:
        current = frozenset(
            q for (p, label, q) in n.transitions if p in current and _reads(label, c)
        )
    return not current.isdisjoint(n.accepting)


def shift(n: NFA, k: int) -> NFA:
    """The same automaton, with k added to every state."""
    return NFA(
        frozenset(s + k for s in n.states),
        frozenset(s + k for s in n.initial),
        frozenset(s + k for s in n.accepting),
        frozenset((p + k, label, q + k) for (p, label, q) in n.transitions),
    )


def _unfinished(r: Regex) -> Never:
    """Stands for a case of build that is not written yet."""
    raise NotImplementedError(f"NFA for {type(r).__name__}")


def build(r: Regex) -> NFA:
    """An NFA whose language is L(r), with states 0, 1, ..., n-1."""
    match r:
        case Epsilon():
            return NFA(frozenset({0}), frozenset({0}), frozenset({0}), frozenset())
        case Char() | AnyChar():
            return NFA(
                frozenset({0, 1}),
                frozenset({0}),
                frozenset({1}),
                frozenset({(0, r, 1)}),
            )
        case Concat():
            _unfinished(r)
        case Alt():
            _unfinished(r)
        case Star():
            _unfinished(r)
        case _:
            assert_never(r)
