"""Recursive-descent parser for the syntax of SPEC.md.

regex   = concat, { "|", concat } ;
concat  = { repeat } ;
repeat  = atom, { "*" | "+" | "?" } ;
atom    = char | "." | "\\", special | "(", regex, ")" ;
"""

from regexlib.ast import SPECIAL, Alt, AnyChar, Char, Concat, Epsilon, Regex, Star


class RegexSyntaxError(ValueError):
    """A pattern that the grammar does not derive."""

    def __init__(self, position: int, message: str) -> None:
        super().__init__(f"position {position}: {message}")
        self.position = position


class _Parser:
    def __init__(self, text: str) -> None:
        self.text = text
        self.pos = 0  # index of the next character to read

    def peek(self) -> str | None:
        """The next character, or None at the end of the text."""
        return self.text[self.pos] if self.pos < len(self.text) else None

    def regex(self) -> Regex:
        r = self.concat()
        while self.peek() == "|":
            self.pos += 1
            r = Alt(r, self.concat())
        return r

    def concat(self) -> Regex:
        parts: list[Regex] = []
        while (c := self.peek()) is not None and c not in "|)":
            parts.append(self.repeat())
        if not parts:
            return Epsilon()
        r = parts[0]
        for part in parts[1:]:
            r = Concat(r, part)  # (ab)c, not a(bc)
        return r

    def repeat(self) -> Regex:
        r = self.atom()
        while (op := self.peek()) is not None and op in "*+?":
            self.pos += 1
            if op == "*":
                r = Star(r)
            elif op == "+":
                r = Concat(r, Star(r))  # r+ is r r*
            else:
                r = Alt(r, Epsilon())  # r? is r|()
        return r

    def atom(self) -> Regex:
        c = self.peek()
        if c is None:
            raise RegexSyntaxError(self.pos, "unexpected end of pattern")
        if c in "*+?":
            raise RegexSyntaxError(self.pos, f"nothing to repeat before {c!r}")
        self.pos += 1
        if c == "(":
            r = self.regex()
            if self.peek() != ")":
                raise RegexSyntaxError(self.pos, "expected ')'")
            self.pos += 1
            return r
        if c == ".":
            return AnyChar()
        if c == "\\":
            e = self.peek()
            if e is None or e not in SPECIAL:
                raise RegexSyntaxError(self.pos, "invalid escape")
            self.pos += 1
            return Char(e)
        return Char(c)


def parse(text: str) -> Regex:
    """The abstract syntax tree of text.

    Raises RegexSyntaxError if text is not derived from `regex`.
    """
    p = _Parser(text)
    r = p.regex()
    if p.pos != len(text):  # something left over: a ')' without '('
        raise RegexSyntaxError(p.pos, "unmatched ')'")
    return r
