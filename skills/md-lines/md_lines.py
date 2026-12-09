"""
# ==============================================
# East Van AI -- AI for the rest of us!
# https://github.com/east-van-ai/md-lines
# contact: east-van-ai@proton.me
# license: MIT
# ==============================================

Print lines START to END of a plain text file, counted from 1, both ends
included. A line ends at a newline and nowhere else. A range also comes
in GitHub's form: md-lines FILE L12-L40 reads the same lines as
md-lines FILE 12 40.

output:
    The lines, each ending in a newline. A trailing carriage return and a
    leading byte order mark are dropped. An END past the last line reads
    to the last line.

exit codes:
    0:     success, this help, and --version
    1:     FILE is missing, a directory, unreadable, or not UTF-8 in the range
    2:     a bad argument, or a START past the last line
"""

import argparse
import os
import re
import sys

__version__ = "0.1.1"

RANGE = re.compile(r"L([0-9]+)-L([0-9]+)")
WHOLE = re.compile(r"-?[0-9]+")


def open_file(path):
    """
    Open FILE for reading as bytes.

    Raises OSError with the message the command line prints.
    """
    try:
        return open(path, "rb")
    except FileNotFoundError:
        raise OSError(f"no such file: {path}") from None
    except IsADirectoryError:
        raise OSError(f"not a file: {path}") from None
    except OSError as error:
        raise OSError(f"cannot read: {path}: {error.strerror}") from None


def iter_lines(handle):
    """
    Yield each line of an open binary file as bytes.

    Splits on \\n only and strips one trailing \\r per line. A final newline
    adds no line. Reads one line at a time, and decodes nothing.
    """
    for raw in handle:
        raw = raw[:-1] if raw.endswith(b"\n") else raw
        yield raw[:-1] if raw.endswith(b"\r") else raw


def decode_line(raw, number, path):
    """
    Return line NUMBER of PATH decoded as UTF-8, dropping a BOM on line 1.

    Raises OSError with the message the command line prints when the line is
    not UTF-8. UnicodeDecodeError is a ValueError, which the command line
    reports as a bad argument, so it never escapes.
    """
    try:
        return raw.decode("utf-8-sig" if number == 1 else "utf-8")
    except UnicodeDecodeError:
        raise OSError(f"{path} is not UTF-8 text (line {number})") from None


def whole_number(token, name):
    """Return TOKEN as an int, or raise ValueError naming NAME."""
    if not WHOLE.fullmatch(token):
        raise ValueError(f"{name} must be a whole number: {token!r}")
    return int(token)


def parse_range(start, end):
    """
    Return (start, end) from the tokens after FILE.

    Two tokens are START and END. One token is a range, L<start>-L<end>:
    GitHub's line-range form, as in a link to #L41-L77, so people and
    models read it as lines. Raises ValueError with
    the message the command line prints.
    """
    if start is None:
        raise ValueError("give START and END, or a range like L48-L62")
    if end is None:
        match = RANGE.fullmatch(start)
        if not match:
            raise ValueError(f"RANGE must look like L48-L62: {start!r}")
        return int(match.group(1)), int(match.group(2))
    return whole_number(start, "START"), whole_number(end, "END")


def check_range(start, end):
    """Raise ValueError when START is below 1 or comes after END."""
    if start < 1:
        raise ValueError("START must be 1 or more")
    if start > end:
        raise ValueError("START must not come after END")


def too_short(count):
    """Return the refusal for a START past the last of COUNT lines."""
    return f"the file has {count} line{'' if count == 1 else 's'}"


def md_lines(path: str, start: int, end: int):
    """
    Read lines START to END of a text file.

    Returns the lines as text, each ending in a newline. An END past the last
    line reads to the last line. Raises ValueError for a bad range or a START
    past the last line, and OSError when PATH is missing, a directory,
    unreadable, or not UTF-8 between START and END, each with the message
    the command line prints. Lines before START are skipped undecoded.
    """
    check_range(start, end)
    picked = []
    count = 0
    with open_file(path) as handle:
        for count, raw in enumerate(iter_lines(handle), 1):
            if count >= start:
                picked.append(decode_line(raw, count, path) + "\n")
            if count == end:
                break
    if count < start:
        raise ValueError(too_short(count))
    return "".join(picked)


def fail(message):
    """Print an error on stderr, named for the program as it was run, and exit 1."""
    sys.stderr.write(f"{os.path.basename(sys.argv[0])}: {message}\n")
    sys.exit(1)


def main():
    """Parse the command line, then print lines START to END of FILE."""
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    parser.add_argument("file", nargs="?", metavar="FILE", help="the file to read")
    parser.add_argument(
        "start",
        nargs="?",
        metavar="START",
        help="the first line, from 1, or a range like L48-L62 in place of both",
    )
    parser.add_argument("end", nargs="?", metavar="END", help="the last line, included")
    args = parser.parse_args()
    if args.file is None:
        parser.print_help()
        return
    try:
        start, end = parse_range(args.start, args.end)
        text = md_lines(args.file, start, end)
    except ValueError as error:
        parser.error(str(error))
    except OSError as error:
        fail(str(error))
    sys.stdout.buffer.write(text.encode("utf-8"))


if __name__ == "__main__":
    main()
