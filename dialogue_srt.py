"""Convert a two-speaker dialogue script into timed SRT subtitles.

Script format, one line per cue:

    Ahmed: مالك؟ انت لسه منمتش؟
    Karim: دي الساعة البيولوجية يا أحمد.

Timing is estimated from word count, which is good enough as a
starting point before fine-tuning against the recorded voice.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

LINE_RE = re.compile(r"^\s*([^:#]{1,30}?)\s*:\s*(.+?)\s*$")


@dataclass
class Cue:
    speaker: str
    text: str
    start: float
    end: float


def parse_script(text: str) -> list[tuple[str, str]]:
    """Return (speaker, line) pairs, skipping blanks and # comments."""
    pairs = []
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        m = LINE_RE.match(raw)
        if not m:
            raise ValueError(f"Cannot parse line: {raw!r} (expected 'Name: text')")
        pairs.append((m.group(1).strip(), m.group(2).strip()))
    if not pairs:
        raise ValueError("Script contains no dialogue lines.")
    return pairs


def estimate_seconds(line: str, words_per_second: float = 2.6, minimum: float = 1.2) -> float:
    words = len(line.split())
    return max(minimum, words / words_per_second)


def build_cues(pairs, gap: float = 0.3, words_per_second: float = 2.6) -> list[Cue]:
    cues, t = [], 0.0
    for speaker, line in pairs:
        dur = estimate_seconds(line, words_per_second)
        cues.append(Cue(speaker, line, t, t + dur))
        t += dur + gap
    return cues


def fmt_ts(seconds: float) -> str:
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def to_srt(cues: list[Cue], show_speaker: bool = True) -> str:
    blocks = []
    for i, c in enumerate(cues, 1):
        body = f"{c.speaker}: {c.text}" if show_speaker else c.text
        blocks.append(f"{i}\n{fmt_ts(c.start)} --> {fmt_ts(c.end)}\n{body}")
    return "\n\n".join(blocks) + "\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("script", type=Path, help="dialogue script (.txt)")
    p.add_argument("-o", "--output", type=Path, help="output .srt (default: stdout)")
    p.add_argument("--gap", type=float, default=0.3, help="silence between cues, seconds")
    p.add_argument("--wps", type=float, default=2.6, help="speaking rate, words per second")
    p.add_argument("--no-speaker", action="store_true", help="omit speaker names from cues")
    args = p.parse_args(argv)
    try:
        pairs = parse_script(args.script.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    srt = to_srt(build_cues(pairs, args.gap, args.wps), show_speaker=not args.no_speaker)
    if args.output:
        args.output.write_text(srt, encoding="utf-8")
    else:
        sys.stdout.write(srt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
