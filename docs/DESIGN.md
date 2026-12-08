# md-lines DESIGN

## The boundary

`md-lines FILE START END` prints lines START to END of a plain text file.
Lines are counted from 1, and both ends are included. It reads one file and
never writes to it.

It is the ranged read that follows md-outline. md-outline prints
`L12-L40 ## Commands`, and `md-lines FILE L12-L40` prints that section. It
is also the command-line twin of the `read_lines` tool that md-ask and
md-scout give a model, and it refuses the same ranges for the same reasons.

It also ships as an agent skill. Most agent hosts already have a ranged
read, so the skill is a fallback: a host without one, or a file where only
md-outline's numbering will do. It costs one small file to have it ready.

The name carries the md- prefix of its companion, though it reads any text
file. The prefix is how a reader finds it next to md-outline. A neutral name
such as `lines` is too generic, and likely to clash with another program.

## Line numbers

The numbering is md-outline's, exactly. A range one tool prints must point at
the same lines in the other.

- Lines split on `\n` only. One trailing `\r` is stripped per line, so a CRLF
  file numbers like any other.
- A lone `\r` inside a line stays part of that line.
- Vertical tab, form feed, file separator, and the Unicode line and
  paragraph separators stay inside their line too.
- A final newline adds no line. `a\nb\n` has two lines.
- A byte order mark on line 1 is dropped.
- Stray bytes print as U+FFFD, and never stop the read.

`str.splitlines()` splits on many more characters, so it is never used.

## Reading on demand

md-lines skips to START, prints through END, and stops. It never loads the
whole file, so the cost of a read follows the range, not the file. A file
with no `\n` at all is one line, and that line is read whole.

The file is read as bytes. Python's text mode splits on a lone `\r` too,
even with `newline=""`, so its numbers drift from md-outline's. Each line is
decoded on its own. A UTF-8 character never contains the byte for `\n`, so
decoding line by line gives the same text as decoding the whole file.

A stripped `\r` does not come back on output. Every line prints with a
plain `\n`.

## Bounds

- **START below 1:** refused.
- **START after END:** refused.
- **END past the last line:** clamped. The read stops at the last line.
- **START past the last line:** refused, with `the file has N lines`.

The first two are checked before the file is opened. A refused range never
prints partial output.

Clamping END is a convenience: a caller asking for "the rest" need not know
the length. A START past the end is different. It means the range is wrong,
most often an outline taken from another version of the file. Printing
nothing, as `sed -n` does, would hide that.

## The command line

```text
md-lines FILE L12-L40
md-lines FILE START END
```

- One token after FILE is a range, two are START and END. No flags beyond
  `-h` and `--version`.
- A bare command prints the help and exits 0.
- Standard input is never read.

The range form takes md-outline's output as printed, so copying a range
cannot introduce a slip. md-outline chose the form because the `L` marks
each number as a line, the way GitHub writes a line range in a link:
`#L41-L77`. People and models both know it, so a range reads right with no
tool beside it. It accepts exactly `L<start>-L<end>` and nothing
looser. `48-62` or a lowercase `l` would each be a guess about what was
meant, and md-outline never prints them. Once parsed, a range is START and
END, under the same bounds.

The house command-line style splits a tool into a parser module, a command
table, and one module per command word, `version` among them. md-lines has
no command words, so it stays one file, and `--version` is the only way to
ask for the version, as in md-outline.

Errors print on standard error. A file problem prints one line, named for
the program as it was run: `md-lines: no such file: notes.md`. A bad
argument goes through argparse, so it prints the usage line first, then
`md-lines: error: the file has 59 lines`. Both shapes match md-outline's.

### Exit codes

The codes are md-outline's: 1 for a file that cannot be read, 2 for a bad
argument. A START past the last line is 2, not 1. The file is fine. The
argument is wrong for it. The skill lists every code with its message.

## One file

The tool is one file, `skills/md-lines/md_lines.py`: standard library only,
no install needed, `python3 md_lines.py FILE START END`. It runs on Python
3.9, the `python3` that ships with macOS.

The installed `md-lines` command runs that same file. The build points into
the skill folder rather than copying it, so the two can never differ. The
version number lives in the file, not in installed metadata, so an
uninstalled copy still knows which release it came from.

`md_lines(path, start, end)` returns the range as text and raises the same
errors the command prints. A host can offer it to a model as a tool. The
command calls it and prints the result, as md-outline does, so the tool and
the command can never disagree. Only the range is held in memory.

## Tests

The fixtures aim at line splitting, since that is where two tools can
disagree. Each case's expected line count comes from md-outline, and is
written into the tests as a number. md-lines has no dependency on
md-outline, at run time or in tests. One Markdown fixture checks that every
range md-outline prints starts on its heading when read back.

A test reads from a pipe that never closes. A reader that loads the whole
file waits forever, and the test fails on its timeout.

## Use of AI

Both the use of AI and its disclosure are deliberate. Code and documentation in
this project are written in collaboration with Artificial Intelligence (AI). The
division of labour: the AI explores, challenges assumptions and edge cases, and
drafts; the human initiates, drafts the designs, explores alongside the AI,
reviews every change, and decides what gets committed.

---

**East Van AI** · AI for the rest of us! · Vancouver, BC, Canada

[github.com/east-van-ai](https://github.com/east-van-ai) · <east-van-ai@proton.me>

Copyright (c) 2026 Go Nakamaru
