import os

ENTRY = """LOCK-6: same character, every shot.
1 ANCHOR: hero "Milo, 9, round face, copper bowl-cut, teal hoodie, mustard shorts, red sneakers, dot eyes, gap tooth." Sheet front/side/back + 6 expressions + hex = REF_MILO_v1; never regenerate.
2 PROMPT: "[REF_MILO_v1] Milo [action] in [place], [WS/MS/CU], 35mm, key light left, flat 2D storybook, thick outline, #0F766E/#F59E0B/#DC2626; negative: new outfit, extra fingers, changed face, text."
3 CONTINUITY: same seed + reference/LoRA 0.7; lock wardrobe/props/background; change ONE variable/shot; match eyeline; cut on action.
4 VOICE: one profile (pitch +2, speed 0.95), max 12 words/shot, phoneme lip-sync; ambience -24dB, music -18dB ducked, SFX on action.
5 QC: upscale 2x, 24fps, deflicker, inpaint hands/face from REF; 1080x1920 H.264, -14 LUFS.
6 FIX: face drift -> raise ref weight; outfit change -> repeat wardrobe line; flicker -> lower motion; lip drift -> re-time dialogue. Reject shots where Milo is not recognizable in 1s."""


def main() -> None:
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(ENTRY)
    with open(path, encoding="utf-8") as f:
        back = f.read()
    assert back == ENTRY
    assert 1 <= len(back) <= 1000, len(back)
    assert back.strip()


if __name__ == "__main__":
    main()
