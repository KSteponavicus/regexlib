"""Reference matcher, straight from the semantics: slow but obviously right."""

from typing import assert_never

from regexlib.ast import Alt, AnyChar, Char, Concat, Epsilon, Regex, Star


def _ends(r: Regex, w: str, i: int) -> set[int]:
    """The positions j such that w[i:j] belongs to L(r)."""
    match r:
        case Epsilon():
            return {i}
        case Char(c):
            return {i + 1} if i < len(w) and w[i] == c else set()
        case AnyChar():
            return {i + 1} if i < len(w) else set()
        case Concat(left, right):
            return {k for j in _ends(left, w, i) for k in _ends(right, w, j)}
        case Alt(left, right):
            return _ends(left, w, i) | _ends(right, w, i)
        case Star(inner):
            reached, todo = {i}, [i]
            while todo:
                for k in _ends(inner, w, todo.pop()):
                    if k not in reached:
                        reached.add(k)
                        todo.append(k)
            return reached
        case _:
            assert_never(r)


def naive(r: Regex, w: str) -> bool:
    """Whether w belongs to L(r)."""
    return len(w) in _ends(r, w, 0)
