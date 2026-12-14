"""LOCK-6 entry generator.

Writes the competition entry text to ``entry.txt`` inside ``OUTPUT_DIR``
(default ``/output``) and then reads it back to prove the file on disk is
exactly the intended formula, inside the 1-1000 character gate.

The formula itself is fixed data: anchor the character once, reuse the
reference in every prompt, change one variable per shot, keep one voice,
QC every frame, and apply a named fix for each common drift failure.
Keeping it as a single literal makes the output deterministic -- the same
bytes on every run, with no timestamps, randomness, or environment input
leaking into the entry text.
"""

import os

# The entry: title line plus the six numbered LOCK steps.
ENTRY = """LOCK-6: same character, every shot.
1 ANCHOR: hero "Milo, 9, round face, copper bowl-cut, teal hoodie, mustard shorts, red sneakers, dot eyes, gap tooth." Sheet front/side/back + 6 expressions + hex = REF_MILO_v1; never regenerate.
2 PROMPT: "[REF_MILO_v1] Milo [action] in [place], [WS/MS/CU], 35mm, key light left, flat 2D storybook, thick outline, #0F766E/#F59E0B/#DC2626; negative: new outfit, extra fingers, changed face, text."
3 CONTINUITY: same seed + reference/LoRA 0.7; lock wardrobe/props/background; change ONE variable/shot; match eyeline; cut on action.
4 VOICE: one profile (pitch +2, speed 0.95), max 12 words/shot, phoneme lip-sync; ambience -24dB, music -18dB ducked, SFX on action.
5 QC: upscale 2x, 24fps, deflicker, inpaint hands/face from REF; 1080x1920 H.264, -14 LUFS.
6 FIX: face drift -> raise ref weight; outfit change -> repeat wardrobe line; flicker -> lower motion; lip drift -> re-time dialogue. Reject shots where Milo is not recognizable in 1s."""

# Competition gate for the entry length, in characters.
MIN_CHARS = 1
MAX_CHARS = 1000

# Structural contract: a title line, then these six numbered sections,
# each exactly once and in this order. The read-back check enforces it so
# a truncated or reordered formula can never pass silently.
TITLE = "LOCK-6: same character, every shot."
SECTION_MARKERS = (
    "1 ANCHOR:",
    "2 PROMPT:",
    "3 CONTINUITY:",
    "4 VOICE:",
    "5 QC:",
    "6 FIX:",
)


def output_path() -> str:
    """Return where entry.txt should be written, creating the directory."""
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.txt")


def write_entry(path: str) -> None:
    """Write the fixed formula to disk as UTF-8, with no trailing newline."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(ENTRY)


def verify_readback(path: str) -> str:
    """Read the file back and assert it is exactly the intended entry.

    Returns the verified text so callers can inspect its length.
    """
    with open(path, encoding="utf-8") as f:
        back = f.read()
    assert back == ENTRY, "read-back differs from the intended entry"
    assert MIN_CHARS <= len(back) <= MAX_CHARS, len(back)
    assert back.strip(), "entry must not be blank"

    # Structure: title first, then exactly the six LOCK sections in order,
    # one per line -- no missing, duplicated, or reordered step.
    lines = back.splitlines()
    assert len(lines) == 1 + len(SECTION_MARKERS), len(lines)
    assert lines[0] == TITLE, lines[0]
    positions = []
    for marker in SECTION_MARKERS:
        assert back.count(marker) == 1, marker
        positions.append(back.index(marker))
    assert positions == sorted(positions), "sections out of order"
    for line, marker in zip(lines[1:], SECTION_MARKERS):
        assert line.startswith(marker), (marker, line[:40])
    return back


def main() -> None:
    path = output_path()
    write_entry(path)
    verify_readback(path)


if __name__ == "__main__":
    main()
