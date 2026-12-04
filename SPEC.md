# regexlib specification

A Python library that tells whether a string matches a regular expression.
Its first user is a log-search tool: the tool reads log lines and asks the
library whether each line contains a pattern.

## Syntax

A pattern is a string derived from `regex` in this grammar (EBNF):

```ebnf
regex   = concat, { "|", concat } ;          (* alternation, lowest precedence *)
concat  = { repeat } ;                       (* none at all: the empty word *)
repeat  = atom, { "*" | "+" | "?" } ;        (* postfix, highest precedence *)
atom    = char | "." | "\", special | "(", regex, ")" ;
special = "|" | "*" | "+" | "?" | "." | "(" | ")" | "\" ;
char    = ? any character not in special ? ;
```

- `ab*` is `a(b*)`; `a|bc` is `a|(bc)`.
- Concatenation and alternation group to the left: `abc` is `(ab)c`.
- The empty pattern `""` and `()` are valid: both match only the empty string.
- Repeated postfix operators are valid: `a**`, `a+?`.
- A special character is matched literally when preceded by `\`: `\.` matches
  a dot. A backslash before any other character is an error.

## Semantics

Each pattern `r` denotes a language `L(r)`:

| Pattern     | Language                          |
|-------------|-----------------------------------|
| `()`        | the empty word only               |
| `a`         | the one-character word `a`        |
| `.`         | every one-character word          |
| `r s`       | `L(r) L(s)`                       |
| `r\|s`      | `L(r) ∪ L(s)`                     |
| `r*`        | `L(r)*`                           |
| `r+`        | `L(r r*)`                         |
| `r?`        | `L(r\|())`                         |

- `.` matches **any** character, a newline included (unlike Python's `re`).
- Matching is **whole-string**: a string matches `r` when it belongs to
  `L(r)`, like `re.fullmatch`. To find `r` anywhere in a line, the tool
  matches `.*(r).*`.
- `r+` and `r?` are shorthands: the parser rewrites them as `r r*` and
  `r|()`.

## API

```python
type Regex = Epsilon | Char | AnyChar | Concat | Alt | Star


def parse(text: str) -> Regex:
    """The abstract syntax tree of text; raises RegexSyntaxError."""


def pretty(r: Regex) -> str:
    """A fully parenthesized pattern such that parse(pretty(r)) == r."""


def nullable(r: Regex) -> bool:
    """Whether the empty word belongs to L(r)."""


def naive(r: Regex, w: str) -> bool:
    """Whether w belongs to L(r); slow, for tests only."""


class RegexSyntaxError(ValueError):
    position: int  # index of the first character that cannot be read
```

The node classes are frozen dataclasses: `Epsilon()`, `Char(char)`,
`AnyChar()`, `Concat(left, right)`, `Alt(left, right)`, `Star(inner)`.

Later versions add `matches(pattern: str, text: str) -> bool`, in time linear
in the length of `text` for every pattern (automata, not backtracking).

## Errors

`parse` raises `RegexSyntaxError`, and no other exception, on every string the
grammar does not derive. `position` is:

| Pattern | Position | Reason                                  |
|---------|----------|-----------------------------------------|
| `(ab`   | 3        | end of pattern, `)` expected            |
| `ab)`   | 2        | `)` without `(`                         |
| `*a`    | 0        | nothing to repeat                       |
| `a\|+`  | 2        | nothing to repeat                       |
| `a\`    | 2        | end of pattern after `\`                |
| `\a`    | 1        | `a` cannot be escaped                   |

## Automata

Module `regexlib.nfa`: nondeterministic finite automata (NFAs), built from
syntax trees with the construction of Part I.

```python
type Label = Char | AnyChar  # a transition reads one given character, or any


@dataclass(frozen=True)
class NFA:
    states: frozenset[int]
    initial: frozenset[int]  # several initial states are allowed
    accepting: frozenset[int]
    transitions: frozenset[tuple[int, Label, int]]  # (source, label, target)


def build(r: Regex) -> NFA:
    """An NFA whose language is L(r)."""


def accepts(n: NFA, w: str) -> bool:
    """Whether the NFA n accepts the word w."""


def shift(n: NFA, k: int) -> NFA:
    """The same automaton, with k added to every state."""
```

- There are **no ε-transitions**: every transition reads exactly one
  character, and the type `Label` makes other transitions unrepresentable.
  An NFA accepts the empty word when one of its initial states is accepting.
- The states of `build(r)` are `0, 1, …, n-1`, where `n` is their number.
  To put two automata side by side, `shift` the second one by the number of
  states of the first: their states are then renamed apart.
- For every tree `r` and word `w`: `accepts(build(r), w) == naive(r, w)`.

`build` works by induction on the tree: it builds the automata of the
subtrees, then combines them. Below, `A` and `B` are the automata of `r1`
and `r2`, or of `r`, and `B` has been shifted.

| Tree             | Automaton                                                       |
|------------------|-----------------------------------------------------------------|
| `Epsilon()`      | one state, initial and accepting, no transition                 |
| `Char(c)`        | states 0 and 1; 0 initial, 1 accepting; one transition `(0, Char(c), 1)` |
| `AnyChar()`      | the same, with the transition `(0, AnyChar(), 1)`               |
| `Alt(r1, r2)`    | `A` and `B` side by side: the union of their states, of their initial states, of their accepting states, and of their transitions |
| `Concat(r1, r2)` | `A` and `B` side by side, with their transitions, and a transition `(f, a, q)` for every accepting state `f` of `A` and every transition `(i, a, q)` of `B` where `i` is initial. Initial states: those of `A`. Accepting states: those of `B` |
| `Star(r)`        | `A`, with its transitions, and a transition `(f, a, q)` for every accepting state `f` of `A` and every transition `(i, a, q)` of `A` where `i` is initial. Initial and accepting states: those of `A` |

TODO (concatenation): Part I does not say what happens when `r1` or `r2`
accepts the empty word. Settle it here before writing the code.

TODO (star): as written above, `Star(r)` does not always accept the empty
word. Settle it here before writing the code.

## Non-goals

- Backreferences (`\1`) and lookaround: they leave the regular languages, and
  would forbid linear-time matching.
- Character classes (`[0-9]`), counted repetition (`a{3}`), anchors (`^`,
  `$`: useless with whole-string matching), Unicode categories.
- A syntax for the empty language `∅`.

## Open questions

- Case-insensitive matching: asked for by the operations team; a flag of
  `matches`, or a rewriting of the pattern? (To decide with the client.)
- Character classes: `[0-9]` is the most common thing the operations team
  types; v2?
- Maximum length of a pattern: none so far.
