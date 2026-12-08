# md-lines - print a range of lines from a text file

![CI](https://github.com/east-van-ai/md-lines/actions/workflows/ci.yaml/badge.svg)

Print lines START to END of a text file, and nothing else. It is the
second half of a two-step read: md-outline hands over the map, and md-lines
reads the one section that matters.

## Why

A long Markdown file is expensive to read whole, for a person scrolling or
for an AI assistant paying for every line. md-outline prints each heading
with the lines its section covers. Here it is on this repo's design doc:

```bash
md-outline docs/DESIGN.md
```

```text
L1-L145 # md-lines DESIGN
L3-L21 ## The boundary
L22-L37 ## Line numbers
L38-L51 ## Reading on demand
L52-L66 ## Bounds
L67-L103 ## The command line
L98-L103 ### Exit codes
L104-L119 ## One file
L120-L130 ## Tests
L131-L145 ## Use of AI
```

md-lines takes a range straight from that outline, exactly as printed:

```bash
md-lines docs/DESIGN.md L52-L66
```

```text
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
```

## What it promises

- **The same line numbers as md-outline.** A range from one tool lands on
  the same lines in the other, CRLF files and stray bytes included.
- **It reads only what it prints.** It stops at END, so a ten-line read of a
  huge log costs ten lines.
- **A wrong range says so.** An END past the last line reads to the end. A
  START past it is refused, with the file's real length.
- **Any text file.** The name follows md-outline, but nothing here is
  Markdown-specific.

## Install

One Python file, standard library only. It runs on the Python 3.9 a Mac
ships with. Install it as a command with uv:

```bash
uv tool install git+https://github.com/east-van-ai/md-lines
```

Then read a range from anywhere:

```bash
md-lines notes.md 1 20
```

Typed alone, `md-lines` prints its help.

## More documentation

- [Design](docs/DESIGN.md): line numbering, bounds, and the command line
- [Skill](skills/md-lines/SKILL.md): the command line, written for an agent
- [Changelog](CHANGELOG.md): project history and releases

## Use of AI

Code and documentation are written in collaboration with remote and local AI; design
decisions, code review, semantic and auditory review, and final judgement stay human.

---

**East Van AI** · AI for the rest of us! · Vancouver, BC, Canada

[github.com/east-van-ai](https://github.com/east-van-ai) · <east-van-ai@proton.me>

Copyright (c) 2026 Go Nakamaru
