import re

from hypothesis import given
from hypothesis import strategies as st
from strategies import regexes, words

from regexlib.ast import Alt, Regex, nullable, pretty
from regexlib.naive import naive
from regexlib.parser import RegexSyntaxError, parse


@given(regexes)
def test_round_trip(r: Regex) -> None:
    assert parse(pretty(r)) == r


@given(st.text(alphabet="ab|*+?.()\\"))
def test_parse_never_crashes(text: str) -> None:
    try:
        parse(text)
    except RegexSyntaxError:
        pass


@given(regexes)
def test_nullable(r: Regex) -> None:
    assert nullable(r) == naive(r, "")


@given(regexes, regexes, words)
def test_union(r1: Regex, r2: Regex, w: str) -> None:
    assert naive(Alt(r1, r2), w) == (naive(r1, w) or naive(r2, w))


@given(regexes, words)
def test_agrees_with_re(r: Regex, w: str) -> None:
    # our "." matches any character; Python's matches any but a newline,
    # which the alphabet of the words does not contain
    assert naive(r, w) == (re.fullmatch(pretty(r), w) is not None)
