# Needs: log search tool

Source: the email of the head of IT operations, and an interview with Samira,
an engineer on call for the production servers and the first user of the tool.

## The need

During an incident, find within a second or two the log lines of the last
hour that mention an error or a given request identifier, on the few servers
involved.

Two pieces of software are concerned:

- the **library** (`regexlib`): what a pattern means, and whether a string
  matches it;
- the **tool** built on it: which files and servers are read, the restriction
  to the last hour, and what is printed.

## Agreed examples

Three lines of a real log:

1. `2026-12-07T10:02:11Z api-4 ERROR timeout after 30s on db7 req=req-7f3a`
2. `2026-12-07T10:02:12Z api-4 warn retrying req-7f3a (attempt 2)`
3. `2026-12-07T10:02:15Z api-2 Error: connection reset by db12`

| Pattern             | Line | Found? | Why                                         |
|---------------------|------|--------|---------------------------------------------|
| `timeout.*db7`      | 1    | yes    | typed during the last incident              |
| `timeout.*db7`      | 2    | no     | neither `timeout` nor `db7`                 |
| `db7.*timeout`      | 1    | no     | the order matters                           |
| `req-7f3a`          | 1, 2 | yes    | the pattern is searched inside the line     |
| `req-7f3a`          | 3    | no     | another request                             |
| `db1`               | 3    | yes    | inside the line, and so inside `db12` too   |
| `db1`               | 1    | no     |                                             |
| `error`             | 1, 3 | yes    | whatever the case: `ERROR`, `Error`         |
| `error`             | 2    | no     | a warning                                   |
| `timeout.*db[0-9]+` | 1    | yes    | a range, as typed during the last incident  |
| `timeout\|reset`    | 1, 3 | yes    | either word                                 |
| `(timeout`          | any  | error  | reported at position 8, where `)` is missing |

## Requirements

Each one says whom it concerns: the library (L), the tool (T), or both.

### Must

- **M1** (L) Patterns are written with ordinary characters, `.` (any
  character), `*`, `|`, and parentheses. *Reason:* this is what Samira typed
  during the last incidents.
- **M2** (L, T) The tool finds a pattern `r` *inside* a line, whereas the
  library matches whole strings: the tool matches `.*(r).*`. *Reason:* every
  example above searches inside a line; this is also why `.` is a must.
- **M3** (L) Every syntax error reports the position of the first character
  that cannot be read, and what was expected there. *Reason:* “I type fast,
  and often wrong”, and `grep` leaves her to find the mistake herself.
  *Check:* one test per kind of error, on the position.
- **M4** (L, T) The answer comes within two seconds on one hour of logs of
  the servers involved. *Reason:* the tool is used during incidents. For the
  library, this means a matching time that does not explode on any pattern.
  *Check:* a timed run, once the volume is known (see the open questions).

### Should

- **S1** (L, T) `error` also finds `Error` and `ERROR`. *Reason:* each service
  writes it its own way; Samira took it for granted and only said it when she
  saw the table. Not a must for the first version: she can write
  `(E|e)(R|r)…` in the meantime, and how to offer it is open.
- **S2** (L) Ranges such as `[0-9]`. *Reason:* used during the last incident;
  not a must, since a range can be written with `|`.

### Could

- **C1** (L) `+`, as in `db[0-9]+`. *Reason:* convenient, but `r+` can be
  written `rr*`.

### Won't (this time)

- **W1** (L) “All of `grep`'s syntax.” *Reason:* she uses a small part of it,
  and some of the rest (backreferences) would make M4 impossible to
  guarantee.
- **W2** (T) Use by the security team, mentioned in the email. *Reason:* nobody
  from that team has been interviewed yet; nothing can be checked.

## Requirements of the library

The input of the specification (`SPEC.md`): M1, M2 (whole-string matching, and
`.`), M3, M4 (matching time), S1, S2, C1, and W1 as a non-goal. The files, the
servers, the last hour, and the output concern the tool only.

## Open questions

- Case-insensitivity (S1): always, or on demand? Offered by the tool, by a
  flag of the matching function, or by rewriting the pattern?
- Volume (M4): how many lines is one hour of logs of “a few servers”, and on
  which machine does the tool run?
- “Suspicious entries”, “easy to use”, and the needs of the security team:
  what does the head of IT operations mean, and whom should we ask?
- “By next month”: which requirements must be in that first delivery?
