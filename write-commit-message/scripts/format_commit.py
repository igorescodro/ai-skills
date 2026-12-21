#!/usr/bin/env python3
"""Wrap and validate commit messages at a strict 72-character line limit."""

from __future__ import annotations

import argparse
import re
import secrets
import subprocess
import sys
import textwrap

MAX_WIDTH = 72
RECENT_COMMIT_LIMIT = 20
URL_RE = re.compile(r"^https?://\S+$")

# Curated pool of single-glyph, widely supported emojis (no flags, skin tones, or ZWJ sequences).
EMOJI_POOL: tuple[str, ...] = (
    # Animals & critters
    "🐶", "🐱", "🐭", "🐹", "🐰", "🦊", "🐻", "🐼", "🐨", "🐯", "🦁", "🐮",
    "🐷", "🐸", "🐵", "🐔", "🐧", "🐦", "🦆", "🦅", "🦉", "🦇", "🐺", "🐗",
    "🐴", "🦄", "🐝", "🐛", "🦋", "🐌", "🐞", "🐜", "🦟", "🦗", "🕷️", "🦂",
    "🐢", "🐍", "🦎", "🦖", "🦕", "🐙", "🦑", "🦐", "🦞", "🦀", "🐡", "🐠",
    "🐟", "🐬", "🐳", "🐋", "🦈", "🐊", "🦓", "🦍", "🦧", "🐘", "🦛", "🦏",
    "🐪", "🐫", "🦒", "🦘", "🦬", "🐃", "🐂", "🐄", "🐎", "🐖", "🐏", "🐑",
    "🦙", "🐐", "🦌", "🐕", "🐩", "🦮", "🐈", "🐓", "🦃", "🦚", "🦜", "🦢",
    "🦩", "🕊️", "🐇", "🦝", "🦨", "🦡", "🦫", "🦦", "🦥", "🐁", "🐀", "🐿️",
    "🦔", "🦭", "🦤", "🪶",
    # Nature & weather
    "🌵", "🎄", "🌲", "🌳", "🌴", "🪵", "🌱", "🌿", "☘️", "🍀", "🎍", "🪴",
    "🎋", "🍃", "🍂", "🍁", "🍄", "🐚", "🪨", "🌾", "💐", "🌷", "🌹", "🥀",
    "🌺", "🌸", "🌼", "🌻", "🌞", "🌝", "🌜", "🌙", "🪐", "💫", "⭐", "🌟",
    "🌠", "🌌", "☁️", "⛅", "⛈️", "🌤️", "🌥️", "🌦️", "🌧️", "🌨️", "🌩️", "🌪️",
    "🌫️", "🌬️", "🌀", "🌈", "☂️", "☔", "⚡", "❄️", "☃️", "⛄", "☄️", "🔥",
    "💧", "🌊", "🪸", "🪷",
    # Food & drink
    "🍏", "🍎", "🍐", "🍊", "🍋", "🍌", "🍉", "🍇", "🍓", "🫐", "🍈", "🍒",
    "🍑", "🥭", "🍍", "🥥", "🥝", "🍅", "🍆", "🥑", "🥦", "🥬", "🥒", "🌶️",
    "🫑", "🌽", "🥕", "🫒", "🧄", "🧅", "🥔", "🍠", "🥐", "🥯", "🍞", "🥖",
    "🥨", "🧀", "🥚", "🍳", "🧈", "🥞", "🧇", "🥓", "🥩", "🍗", "🍖", "🦴",
    "🌭", "🍔", "🍟", "🍕", "🫓", "🥪", "🥙", "🧆", "🌮", "🌯", "🫔", "🥗",
    "🥘", "🫕", "🥫", "🍝", "🍜", "🍲", "🍛", "🍣", "🍱", "🥟", "🦪", "🍤",
    "🍙", "🍚", "🍘", "🍥", "🥠", "🥮", "🍢", "🍡", "🍧", "🍨", "🍦", "🥧",
    "🧁", "🍰", "🎂", "🍮", "🍭", "🍬", "🍫", "🍿", "🍩", "🍪", "🌰", "🥜",
    "🍯", "🥛", "🍼", "🫖", "☕", "🍵", "🧃", "🥤", "🧋", "🍶", "🍺", "🍻",
    "🥂", "🍷", "🥃", "🍸", "🍹", "🧉", "🍾", "🧊",
    # Travel & places
    "🚀", "🛸", "🛰️", "🚁", "🛶", "⛵", "🚤", "🛥️", "🛳️", "⛴️", "🚢", "🚂",
    "🚃", "🚄", "🚅", "🚆", "🚇", "🚈", "🚉", "🚊", "🚝", "🚞", "🚋", "🚌",
    "🚎", "🚐", "🚑", "🚒", "🚓", "🚕", "🚗", "🚙", "🛻", "🚚", "🚛", "🚜",
    "🏎️", "🏍️", "🛵", "🚲", "🛴", "🛹", "🛼", "🛞", "🪂", "⚓", "🪝", "⛽",
    "🚧", "🚦", "🚥", "🗺️", "🗿", "🗽", "🗼", "🏰", "🏯", "🏟️", "🎡", "🎢",
    "🎠", "⛲", "⛱️", "🏖️", "🏝️", "🏜️", "🌋", "⛰️", "🏔️", "🗻", "🏕️", "⛺",
    "🛖", "🏠", "🏡", "🏢", "🏛️", "🧭",
    # Objects, music & activities
    "🎈", "🎏", "🎀", "🎁", "🎊", "🎉", "🎎", "🏮", "🎐", "🧧", "🪁", "🔮",
    "🪄", "🧿", "🎮", "🕹️", "🎰", "🎲", "🧩", "🧸", "🪅", "🪆", "♟️", "🃏",
    "🀄", "🎴", "🎭", "🖼️", "🎨", "🧵", "🪡", "🧶", "🪢", "👓", "🕶️", "🥽",
    "🎩", "🎓", "🧢", "🪖", "👑", "💍", "💎", "🎒", "🧳", "🧦", "🧤", "🧣",
    "🌂", "💈", "⚖️", "🧰", "🧲", "🪜", "🧱", "🔩", "⚙️", "🪛", "🔋", "🪫",
    "🔌", "💡", "🔦", "🕯️", "🪔", "🧯", "🛒", "🧺", "🧹", "🪠", "🪣", "🧼",
    "🫧", "🪥", "🧽", "🪞", "🛋️", "🪑", "🚪", "🗝️", "🔑", "🪃", "🏹", "🎣",
    "🤿", "🥊", "🥋", "🎽", "🛷", "⛸️", "🥌", "🎿", "⛷️", "🏂", "🎸", "🪕",
    "🎻", "🥁", "🪘", "🎷", "🎺", "🪗", "🎹", "🎤", "🎧", "📻", "📺", "📷",
    "📸", "📹", "📼", "🔍", "🔎", "🔬", "🔭", "📡", "⏰", "⏱️", "⏲️", "🕰️",
    "⏳", "⌛", "🌡️", "💌", "📎", "🖇️", "✂️", "🖍️", "🖌️", "🪙", "🏺", "🪩",
    "🪭", "🫠", "🫥", "🎃", "👻", "👾", "🤖",
)


def get_recent_emojis(limit: int = RECENT_COMMIT_LIMIT) -> set[str]:
    """Return emojis used at the start of recent git commit subjects."""
    try:
        result = subprocess.run(
            ["git", "log", f"-n{limit}", "--format=%s"],
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return set()

    if result.returncode != 0:
        return set()

    used: set[str] = set()
    for subject in result.stdout.splitlines():
        token = subject.strip().split(" ", 1)[0]
        if token in EMOJI_POOL:
            used.add(token)
    return used


def pick_random_emoji(exclude_recent: bool = True) -> str:
    """Pick a uniformly random emoji, avoiding recent commit emojis when possible."""
    recent = get_recent_emojis() if exclude_recent else set()
    candidates = [emoji for emoji in EMOJI_POOL if emoji not in recent]
    if not candidates:
        candidates = list(EMOJI_POOL)
    return secrets.choice(candidates)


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
    parser.add_argument(
        "--random-emoji",
        action="store_true",
        help="Prepend a random emoji to the title, avoiding emojis from recent commits.",
    )
    args = parser.parse_args()

    raw = sys.stdin.read()
    try:
        title, paragraphs = split_blocks(raw)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.random_emoji:
        title = f"{pick_random_emoji()} {title}"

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
