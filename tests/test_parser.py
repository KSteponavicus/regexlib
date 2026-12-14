import pytest

from regexlib.ast import Alt, AnyChar, Char, Concat, Epsilon, Regex, Star
from regexlib.parser import RegexSyntaxError, parse

a, b, c = Char("a"), Char("b"), Char("c")


@pytest.mark.parametrize(
    "text, expected",
    [
        ("", Epsilon()),
        ("()", Epsilon()),
        ("a", a),
        ("ab", Concat(a, b)),
        ("abc", Concat(Concat(a, b), c)),  # left associative
        ("a|b", Alt(a, b)),
        ("a|b|c", Alt(Alt(a, b), c)),
        ("ab*", Concat(a, Star(b))),  # star binds tighter
        ("a|bc", Alt(a, Concat(b, c))),  # concatenation binds tighter
        ("(a|b)*", Star(Alt(a, b))),
        ("a**", Star(Star(a))),
        ("a|", Alt(a, Epsilon())),
        (".", AnyChar()),
        ("a+", Concat(a, Star(a))),
        ("a?", Alt(a, Epsilon())),
        ("\\*", Char("*")),
        ("\\.", Char(".")),
        ("\\\\", Char("\\")),
    ],
)
def test_parse(text: str, expected: Regex) -> None:
    assert parse(text) == expected


@pytest.mark.parametrize(
    "text, position",
    [
        ("(ab", 3),  # unmatched (: the error is at the end
        ("ab)", 2),  # unmatched )
        ("*a", 0),  # nothing to repeat
        ("a|+", 2),
        ("a\\", 2),  # trailing backslash
        ("\\a", 1),  # escape of a character that is not special
    ],
)
def test_syntax_error_position(text: str, position: int) -> None:
    with pytest.raises(RegexSyntaxError) as info:
        parse(text)
    assert info.value.position == position
