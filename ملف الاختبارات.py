import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from dialogue_srt import build_cues, fmt_ts, parse_script, to_srt


def test_parse_skips_comments_and_blanks():
    pairs = parse_script("# intro\n\nAhmed: مالك؟\nKarim: تمام\n")
    assert pairs == [("Ahmed", "مالك؟"), ("Karim", "تمام")]


def test_parse_rejects_bad_line():
    try:
        parse_script("no colon here")
        assert False
    except ValueError:
        pass


def test_cues_are_sequential_with_gap():
    cues = build_cues([("A", "one two three"), ("B", "four")], gap=0.5)
    assert cues[0].start == 0.0
    assert abs(cues[1].start - (cues[0].end + 0.5)) < 1e-9


def test_fmt_ts():
    assert fmt_ts(3661.25) == "01:01:01,250"


def test_srt_shape():
    srt = to_srt(build_cues([("Ahmed", "مالك؟")]))
    assert srt.startswith("1\n00:00:00,000 --> ")
    assert "Ahmed: مالك؟" in srt
