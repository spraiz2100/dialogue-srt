# dialogue-srt

Convert a two-speaker dialogue script into timed **SRT subtitles** —
built for short-form educational videos (TikTok / Reels / Shorts),
with full Arabic (RTL) text support.

## Why

Writing subtitles by hand for every short video is slow. Write the
script the way you already write it, one line per speaker, and get a
ready-to-import `.srt` with estimated timing you can fine-tune in
your editor.

## Usage

```bash
python dialogue_srt.py example.txt -o subtitles.srt
```

Script format — one line per cue, `#` for comments:

```
Ahmed: مالك؟ انت لسه منمتش؟
Karim: دي الساعة البيولوجية، جسمك لسه على توقيت البلد التاني.
```

Options:

| Flag | Default | Meaning |
|---|---|---|
| `--gap` | `0.3` | Silence between cues, in seconds |
| `--wps` | `2.6` | Speaking rate, words per second |
| `--no-speaker` | off | Omit speaker names from cues |

## Tests

```bash
python -m pytest tests/
```

## License

MIT
