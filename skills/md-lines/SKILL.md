---
name: md-lines
description: Print lines START to END of a text file, counted from 1. Use to read one section of a long file, such as a range md-outline gives, and nothing else.
---

# md-lines: print a range of lines from a text file

`md_lines.py` prints lines START to END of a text file, counted from 1, both
ends included. A range in GitHub's form, such as `L48-L62`, works as is.

## When to run it

Most hosts already have a ranged read. With one, read the range with the
host's own tool. This skill is not needed.

Run it when:

- the host has no ranged read, or
- the line numbers must be exact, as in a file with a lone `\r`, where
  another reader may count differently.

Skip it for a short file, or one already read this session.

## Usage

`md_lines.py` sits in the same folder as this SKILL.md. Run it with that
folder's real path:

```bash
python3 <this skill's folder>/md_lines.py FILE L48-L62
python3 <this skill's folder>/md_lines.py FILE 48 62
```

The two lines read the same lines. Pass a range exactly as printed, or its
two numbers. When the `md-lines` command is installed, `md-lines` is the
same program.

- One FILE and one range per run.
- The range form is exactly `L<start>-L<end>`, GitHub's line-range form.
  `48-62`, a lowercase `l`, and a lone `L48` are refused.
- It only reads FILE, never writes to it, and never reads piped input.
- It reads only as far as END, so a short range of a huge file is cheap.
- Standard library only, Python 3.9 or later. Nothing to install.

## Output

The lines, each ending in a newline, and nothing else: no line numbers, no
header.

- Lines split on `\n` only, the same numbers `grep -n` gives. A CRLF file
  numbers like any other.
- A trailing `\r` and a byte order mark on line 1 are dropped.
- **A byte that is not UTF-8 inside the range is an error,** and nothing is
  printed. One outside the range is never read, so it does no harm.
- **An END past the last line reads to the last line.** To read to the end
  of a file without knowing its length, use a large END.
- **A START past the last line is an error,** and the message gives the
  file's real length. It usually means the range came from another
  version of the file: take it again from the current one.

## Exit codes

| Command line | Result | Exit |
| --- | --- | --- |
| `md_lines.py` | help | 0 |
| `md_lines.py FILE L12-L40` | lines 12 to 40, or to the last line | 0 |
| `md_lines.py FILE 12 40` | the same | 0 |
| `md_lines.py FILE 90 99` on a 59-line file | `md_lines.py: error: the file has 59 lines` | 2 |
| `md_lines.py FILE 40 12` | `md_lines.py: error: START must not come after END` | 2 |
| `md_lines.py FILE 0 5` | `md_lines.py: error: START must be 1 or more` | 2 |
| `md_lines.py FILE ten 12` | `md_lines.py: error: START must be a whole number: 'ten'` | 2 |
| `md_lines.py FILE 12` | `md_lines.py: error: RANGE must look like L48-L62: '12'` | 2 |
| `md_lines.py FILE` | `md_lines.py: error: give START and END, or a range like L48-L62` | 2 |
| `md_lines.py no/such.md 1 5` | `md_lines.py: no such file: no/such.md` | 1 |
| `md_lines.py some/dir 1 5` | `md_lines.py: not a file: some/dir` | 1 |
| `md_lines.py FILE 12 40`, a bad byte on line 20 | `md_lines.py: FILE is not UTF-8 text (line 20)` | 1 |
| `md_lines.py --version` | `md_lines.py 0.x.y` | 0 |

- `0`: success, the help, and the version line
- `1`: FILE is missing, a directory, unreadable, or not UTF-8 in the range,
  as `md_lines.py: <what>` on stderr
- `2`: a bad argument, printed after the usage line, as argparse prints its
  own

A START below 1 or after END is refused before the file is opened. A
refused range prints nothing on stdout.

## Why it works this way

The reasoning behind the line numbering and the bounds is in
[DESIGN.md](https://github.com/east-van-ai/md-lines/blob/main/docs/DESIGN.md).
