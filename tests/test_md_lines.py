"""Drive the real md_lines.py in a subprocess against the fixtures."""

import os
import re
import subprocess
import sys
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "md-lines" / "md_lines.py"
FIXTURES = ROOT / "fixtures"

# Line counts, one per \n, as grep -c '' counts them.
COUNTS = {
    "bom.txt": 2,
    "crlf.txt": 3,
    "line-separators.txt": 3,
    "lone-cr.txt": 2,
    "no-final-newline.txt": 3,
    "sections.md": 22,
}

# One range per splitting fixture, and the exact bytes it prints.
RANGES = [
    ("lone-cr.txt", 1, 1, b"a\rb\n"),
    ("lone-cr.txt", 2, 2, b"c\n"),
    ("crlf.txt", 2, 3, b"two\nthree\n"),
    ("bom.txt", 1, 1, b"first\n"),
    ("no-final-newline.txt", 3, 3, b"gamma\n"),
    ("replacement-char.txt", 2, 2, "keep \ufffd this\n".encode()),
    ("line-separators.txt", 1, 3, "tab\x0bvt\nfs\x1cgs\nls ps end\n".encode()),
]


def run(*args, timeout=10):
    """Run md_lines.py with ARGS and return the completed process."""
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        check=False,
        timeout=timeout,
    )


@pytest.mark.parametrize("name", sorted(COUNTS))
def test_count(name):
    """A whole-file read prints as many lines as the file holds."""
    result = run(FIXTURES / name, 1, 1000000)
    assert result.returncode == 0
    assert result.stderr == b""
    assert result.stdout.count(b"\n") == COUNTS[name]


@pytest.mark.parametrize("name, start, end, expected", RANGES)
def test_range_bytes(name, start, end, expected):
    """A range prints its lines with \\r and the BOM stripped."""
    result = run(FIXTURES / name, start, end)
    assert result.returncode == 0
    assert result.stdout == expected


@pytest.mark.parametrize("start, end, expected", [(1, 1, b"good\n"), (3, 3, b"end\n")])
def test_bad_byte_outside_range(start, end, expected):
    """A bad byte before START or past END goes unseen."""
    result = run(FIXTURES / "stray-bytes.txt", start, end)
    assert result.returncode == 0
    assert result.stdout == expected


@pytest.mark.parametrize("start, end", [(2, 2), (1, 3)])
def test_bad_byte_in_range(start, end):
    """A bad byte inside the range is refused, and nothing is printed."""
    path = FIXTURES / "stray-bytes.txt"
    result = run(path, start, end)
    assert result.returncode == 1
    assert result.stdout == b""
    assert result.stderr == f"md_lines.py: {path} is not UTF-8 text (line 2)\n".encode()


def test_bad_byte_counted_past():
    """A START past the last line counts a bad line without decoding it."""
    result = run(FIXTURES / "stray-bytes.txt", 4, 4)
    assert result.returncode == 2
    assert result.stderr.endswith(b"error: the file has 3 lines\n")


def test_bad_byte_after_bom(tmp_path):
    """A bad byte on line 1 is refused, BOM or not."""
    path = tmp_path / "bom-bad.txt"
    path.write_bytes(b"\xef\xbb\xbfok \xff\n")
    result = run(path, 1, 1)
    assert result.returncode == 1
    assert result.stderr.endswith(b"is not UTF-8 text (line 1)\n")


def outline():
    """Return (start, end, heading) for every line of sections.outline."""
    rows = []
    for line in (FIXTURES / "sections.outline").read_text().splitlines():
        span, heading = line.split(" ", 1)
        start, end = span.split("-")
        rows.append((int(start[1:]), int(end[1:]), heading))
    return rows


@pytest.mark.parametrize("start, end, heading", outline())
def test_outline_parity(start, end, heading):
    """Each outline range starts on its heading and spans its lines."""
    first = run(FIXTURES / "sections.md", start, start)
    assert first.stdout.decode() == heading + "\n"
    span = run(FIXTURES / "sections.md", start, end)
    assert span.stdout.count(b"\n") == end - start + 1


def test_end_past_last_line_is_clamped():
    """An END past the last line reads to the last line."""
    result = run(FIXTURES / "crlf.txt", 3, 99)
    assert result.returncode == 0
    assert result.stdout == b"three\n"


def test_start_past_last_line():
    """A START past the last line is refused with the line count."""
    result = run(FIXTURES / "crlf.txt", 4, 5)
    assert result.returncode == 2
    assert result.stdout == b""
    assert result.stderr.endswith(b"md_lines.py: error: the file has 3 lines\n")


def test_one_line_message(tmp_path):
    """A file of one line is refused as having 1 line."""
    path = tmp_path / "one.txt"
    path.write_bytes(b"only\n")
    result = run(path, 2, 2)
    assert result.stderr.endswith(b"error: the file has 1 line\n")


def test_empty_file():
    """An empty file has 0 lines, so any START is refused."""
    result = run(FIXTURES / "empty.txt", 1, 1)
    assert result.returncode == 2
    assert result.stderr.endswith(b"error: the file has 0 lines\n")


def test_start_after_end_checked_before_open():
    """START after END is refused even for a file that does not exist."""
    result = run("no-such-file.txt", 5, 3)
    assert result.returncode == 2
    assert result.stderr.endswith(b"error: START must not come after END\n")


def test_start_below_one_checked_before_open():
    """A START of 0 is refused even for a file that does not exist."""
    result = run("no-such-file.txt", 0, 3)
    assert result.returncode == 2
    assert result.stderr.endswith(b"error: START must be 1 or more\n")


def test_start_not_a_number():
    """A START that is not a whole number is refused, naming it."""
    result = run(FIXTURES / "crlf.txt", "two", 3)
    assert result.returncode == 2
    assert result.stderr.endswith(b"error: START must be a whole number: 'two'\n")


def test_end_not_a_number():
    """An END that is not a whole number is refused, naming it."""
    result = run(FIXTURES / "crlf.txt", 2, "three")
    assert result.returncode == 2
    assert result.stderr.endswith(b"error: END must be a whole number: 'three'\n")


def test_file_alone():
    """FILE with no range asks for one, naming both forms."""
    result = run(FIXTURES / "crlf.txt")
    assert result.returncode == 2
    assert result.stderr.endswith(
        b"error: give START and END, or a range like L48-L62\n"
    )


def test_range_form_matches_numbers():
    """L2-L3 prints the same bytes as 2 3."""
    assert run(FIXTURES / "crlf.txt", "L2-L3").stdout == b"two\nthree\n"


@pytest.mark.parametrize("start, end, heading", outline())
def test_outline_range_as_printed(start, end, heading):
    """Each outline range, passed as printed, starts on its heading."""
    result = run(FIXTURES / "sections.md", f"L{start}-L{end}")
    assert result.returncode == 0
    assert result.stdout.decode().split("\n")[0] == heading
    assert result.stdout.count(b"\n") == end - start + 1


def test_range_end_clamped():
    """A range END past the last line reads to the last line."""
    assert run(FIXTURES / "crlf.txt", "L3-L99").stdout == b"three\n"


def test_range_start_past_last_line():
    """A range START past the last line is refused with the line count."""
    result = run(FIXTURES / "crlf.txt", "L9-L12")
    assert result.returncode == 2
    assert result.stderr.endswith(b"error: the file has 3 lines\n")


@pytest.mark.parametrize(
    "token, message",
    [
        ("L0-L3", b"error: START must be 1 or more\n"),
        ("L5-L3", b"error: START must not come after END\n"),
    ],
)
def test_range_checked_before_open(token, message):
    """A bad range is refused even for a file that does not exist."""
    result = run("no-such-file.txt", token)
    assert result.returncode == 2
    assert result.stderr.endswith(message)


@pytest.mark.parametrize("token", ["48", "48-62", "l2-l3", "L2", "L2-3", "L2-L3 "])
def test_malformed_range(token):
    """Only the exact L<start>-L<end> form is a range."""
    result = run(FIXTURES / "crlf.txt", token)
    assert result.returncode == 2
    assert result.stdout == b""
    assert result.stderr.endswith(
        f"error: RANGE must look like L48-L62: {token!r}\n".encode()
    )


def test_missing_file():
    """A missing FILE exits 1 with a one-line message."""
    result = run("no-such-file.txt", 1, 2)
    assert result.returncode == 1
    assert result.stderr == b"md_lines.py: no such file: no-such-file.txt\n"


def test_directory():
    """A directory exits 1 with a one-line message."""
    result = run(FIXTURES, 1, 2)
    assert result.returncode == 1
    assert result.stderr == f"md_lines.py: not a file: {FIXTURES}\n".encode()


def test_no_arguments():
    """A bare call prints the help and exits 0."""
    result = run()
    assert result.returncode == 0
    assert result.stdout.startswith(b"usage:")


def test_stops_at_end(tmp_path):
    """A read stops at END, so a pipe that never closes still returns."""
    fifo = tmp_path / "pipe"
    os.mkfifo(fifo)
    release = threading.Event()

    def writer():
        """Write three lines, then hold the pipe open until released."""
        try:
            with open(fifo, "wb") as handle:
                handle.write(b"one\ntwo\nthree\n")
                handle.flush()
                release.wait(30)
        except BrokenPipeError:
            pass

    thread = threading.Thread(target=writer)
    thread.start()
    try:
        result = run(fifo, 1, 2, timeout=5)
    finally:
        release.set()
        # A reader that never opened the pipe leaves the writer blocked in open().
        os.close(os.open(fifo, os.O_RDONLY | os.O_NONBLOCK))
        thread.join()
    assert result.returncode == 0
    assert result.stdout == b"one\ntwo\n"


def test_version_flag():
    """--version prints the program and a 0.x.y version."""
    result = run("--version")
    assert result.returncode == 0
    assert re.fullmatch(rb"md_lines\.py 0\.\d+\.\d+\n", result.stdout)
    assert result.stderr == b""


def test_version_alone_is_a_file_name():
    """A bare version is FILE with no range."""
    result = run("version")
    assert result.returncode == 2
    assert result.stdout == b""
    assert result.stderr.endswith(
        b"error: give START and END, or a range like L48-L62\n"
    )


def installed(*argv):
    """Run main() as the md-lines entry point runs it, with ARGV."""
    code = (
        "import sys; sys.path.insert(0, 'skills/md-lines'); import md_lines; "
        f"sys.argv = ['md-lines', *{list(argv)!r}]; md_lines.main()"
    )
    return subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, capture_output=True, check=False
    )


def test_installed_version():
    """Installed, the version line names md-lines."""
    result = installed("--version")
    assert re.fullmatch(rb"md-lines 0\.\d+\.\d+\n", result.stdout)


def test_installed_name():
    """Installed, an error names md-lines."""
    result = installed("fixtures/nope.txt", "1", "2")
    assert result.returncode == 1
    assert result.stderr == b"md-lines: no such file: fixtures/nope.txt\n"
