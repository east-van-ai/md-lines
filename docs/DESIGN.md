# md-lines DESIGN

## The boundary

`md-lines FILE START END` prints lines START to END of a plain text file.
Lines are counted from 1, and both ends are included. It reads one file and
never writes to it.

A range also comes as one token, `md-lines FILE L12-L40`, so a range an
outline prints, such as md-outline's `L12-L40 ## Commands`, reads back as
is. md-outline maps a long file, and md-lines reads one piece of the map.
Both count lines the same way, so a range from one is exact in the other.

It ships as an agent skill too. Most agent hosts already have a ranged
read, so the skill is a fallback: a host without one, or a file where
another reader counts lines differently. It costs one small file to have it
ready.

The md- prefix marks a tool made for long Markdown files, though md-lines
reads any text file. A neutral name such as `lines` is too generic, and
likely to clash with another program.

## Line numbers

A line ends at `\n` and nowhere else, the numbers `grep -n` and `sed` give.
A range taken from any of them points at the same lines.

- Lines split on `\n` only. One trailing `\r` is stripped per line, so a CRLF
  file numbers like any other.
- A lone `\r` inside a line stays part of that line.
- Vertical tab, form feed, file separator, and the Unicode line and
  paragraph separators stay inside their line too.
- A final newline adds no line. `a\nb\n` has two lines.
- A byte order mark on line 1 is dropped.

`str.splitlines()` splits on many more characters, so it is never used.

## Reading on demand

md-lines skips to START, prints through END, and stops. It never loads the
whole file, so the cost of a read follows the range, not the file. A file
with no `\n` at all is one line, and that line is read whole.

The file is read as bytes. Python's text mode splits on a lone `\r` too,
even with `newline=""`, so a lone `\r` would open a line of its own. Each
line is decoded on its own. A UTF-8 character never contains the byte for
`\n`, so decoding line by line gives the same text as decoding the whole file.

Only the range is decoded, and the decode is strict. A byte that is not
UTF-8 between START and END refuses the read:
`md-lines: notes.md is not UTF-8 text (line 12)`. Printing U+FFFD in its
place would hand back text the file does not hold, with no sign of the
loss. Lines before START are skipped as bytes, and nothing past END is read,
so a bad byte outside the range goes unseen. md-lines refuses exactly when
it would otherwise print garbage. A U+FFFD already in the file is valid
UTF-8, and prints.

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

The range form is GitHub's, as in a link to `#L41-L77`. The `L` marks each
number as a line. People and models both know it, so a range reads right
with no tool beside it, and a range copied as printed cannot slip. It
accepts exactly `L<start>-L<end>` and nothing looser. `48-62` or a
lowercase `l` would each be a guess about what was meant. Once parsed, a
range is START and END, under the same bounds.

The house command-line style splits a tool into a parser module, a command
table, and one module per command word, `version` among them. md-lines has
no command words, so it stays one file, and `--version` is the only way to
ask for the version.

Errors print on standard error. A file problem prints one line, named for
the program as it was run: `md-lines: no such file: notes.md`. A bad
argument goes through argparse, so it prints the usage line first, then
`md-lines: error: the file has 59 lines`.

### Exit codes

1 is for a file that cannot be read, or is not UTF-8 in the range. 2 is
for a bad argument, argparse's own code. A START past the last line is 2,
not 1. The file is fine. The argument is wrong for it. The skill lists every
code with its message.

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
command calls it and prints the result, so the tool and the command can
never disagree. Only the range is held in memory.

## Tests

The fixtures aim at line splitting, since that is where readers disagree.
Each case's expected line count is written into the tests as a number, one
per `\n`. No test runs another tool. One Markdown fixture sits beside its
outline, and every range in that outline must start on its heading when
read back.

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
