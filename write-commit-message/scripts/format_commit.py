#!/usr/bin/env python3
"""Wrap and validate commit messages at a strict 72-character line limit."""

from __future__ import annotations

import argparse
import re
import sys
import textwrap

MAX_WIDTH = 72
URL_RE = re.compile(r"^https?://\S+$")


def split_blocks(raw: str) -> tuple[str, list[str]]:
    lines = [line.strip() for line in raw.strip().splitlines()]
    if not lines or not lines[0]:
        raise ValueError("Commit message is empty.")

    title = lines[0]
    rest = lines[1:]

    # Drop leading blank lines between title and body.
    while rest and not rest[0]:
        rest.pop(0)

    paragraphs: list[str] = []
    current: list[str] = []
    for line in rest:
        if not line:
            if current:
                paragraphs.append(" ".join(current))
                current = []
        else:
            current.append(line)
    if current:
        paragraphs.append(" ".join(current))

    return title, paragraphs


def wrap_paragraph(paragraph: str, width: int = MAX_WIDTH) -> list[str]:
    wrapped = textwrap.fill(
        paragraph,
        width=width,
        break_long_words=False,
        break_on_hyphens=False,
    )
    return wrapped.splitlines()


def validate_lengths(title: str, body_paragraphs: list[list[str]], width: int = MAX_WIDTH) -> list[str]:
    errors: list[str] = []
    if len(title) > width:
        errors.append(f"Title is {len(title)} chars (max {width}): {title}")

    for p_idx, lines in enumerate(body_paragraphs, start=1):
        for l_idx, line in enumerate(lines, start=1):
            if len(line) > width and not URL_RE.match(line):
                errors.append(
                    f"Paragraph {p_idx}, line {l_idx} is {len(line)} chars (max {width}): {line}"
                )
    return errors


def escape_markdown(line: str) -> str:
    return line.replace("`", r"\`")


def format_output(title: str, body_paragraphs: list[list[str]], markdown: bool) -> str:
    out_title = escape_markdown(title) if markdown else title
    if not body_paragraphs:
        return out_title

    rendered_paragraphs: list[str] = []
    for lines in body_paragraphs:
        if markdown:
            escaped = [escape_markdown(line) for line in lines]
            # Add two trailing spaces on non-final lines for Markdown hard line breaks.
            joined = "\n".join(
                f"{line}  " if idx < len(escaped) - 1 else line
                for idx, line in enumerate(escaped)
            )
            rendered_paragraphs.append(joined)
        else:
            rendered_paragraphs.append("\n".join(lines))

    return f"{out_title}\n\n" + "\n\n".join(rendered_paragraphs)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Wrap and validate a commit message at 72 characters per line."
    )
    parser.add_argument(
        "--width",
        type=int,
        default=MAX_WIDTH,
        help=f"Maximum line width in characters (default: {MAX_WIDTH}).",
    )
    parser.add_argument(
        "--markdown",
        action="store_true",
        help="Format for plain Markdown output (escape backticks and preserve hard line breaks).",
    )
    args = parser.parse_args()

    raw = sys.stdin.read()
    try:
        title, paragraphs = split_blocks(raw)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    wrapped_paragraphs = [wrap_paragraph(p, width=args.width) for p in paragraphs]
    errors = validate_lengths(title, wrapped_paragraphs, width=args.width)
    if errors:
        for err in errors:
            print(f"Error: {err}", file=sys.stderr)
        return 1

    print(format_output(title, wrapped_paragraphs, markdown=args.markdown))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
