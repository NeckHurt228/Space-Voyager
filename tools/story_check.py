#!/usr/bin/env python3
"""Check a story script against the measured shape of the Davee3D Shorts.

  python3 tools/story_check.py script.txt [--format becomes|hide] [--wpm 225] [--object "cardboard box"]

The limits come from nine real scripts (see .claude/skills/one-take-story-shorts/evidence.md).
FAIL = outside everything that was measured. WARN = allowed, but needs a reason. Exit code 1 if anything fails.
"""
import argparse, re, sys

LIMITS = {
    "becomes": dict(words=(200, 275), but=(4, 7), so=(5, 6), hook=29, beat=48, sentence=39),
    "hide": dict(words=(195, 230), but=(4, 7), so=(5, 7), hook=17, beat=46, sentence=32),
}
SPLIT = re.compile(r"(?i)(?:(?<=[.!?])\s+|,\s+)(?=(?:but|so)\b(?!\s+(?:big|fast|loud|mad|jealous|tall|many|much|hard)\b))")
SIZE = re.compile(r"(?i)\b(giant|huge|massive|gigantic|twice|times|bigger|biggest|taller|tallest|longest|whole|ultimate|thousand)\b")
LIST3 = re.compile(r"(?i)\b[^,.;]+,\s[^,.;]+,?\s(?:and|or)\s[^,.;]+")
VAGUE = re.compile(r"(?i)\b(amazing|awesome|incredible|beautiful|interesting|basically|actually|literally|suddenly|realize[sd]?|feel(?:s|ing)?|decide[sd]?)\b")


def beats(text):
    return [b.strip() for b in SPLIT.split(text) if b.strip()]


def check(text, fmt="becomes", wpm=225, obj=None):
    lim, out = LIMITS[fmt], []
    text = re.sub(r"\s+", " ", text).strip()
    words, bs = text.split(), beats(text)
    kind = lambda b: re.sub(r"\W", "", b.split()[0]).lower()
    say = lambda level, msg: out.append((level, msg))
    rng = lambda name, v, lo, hi: say("ok" if lo <= v <= hi else "FAIL", f"{name}: {v} (measured {lo} to {hi})")
    rng("words", len(words), *lim["words"])
    rng("BUT beats", sum(kind(b) == "but" for b in bs), *lim["but"])
    rng("SO beats", sum(kind(b) == "so" for b in bs), *lim["so"])
    first_so = next((i for i, b in enumerate(bs) if kind(b) == "so"), len(bs))
    hook = sum(len(b.split()) for b in bs[:first_so]) if fmt == "becomes" else len(bs[0].split())
    say("ok" if hook <= lim["hook"] else "FAIL", f"hook: {hook} words, about {hook / wpm * 60:.1f} s (longest measured {lim['hook']})")
    for b in bs:
        if len(b.split()) > lim["beat"]:
            say("FAIL", f"beat too long ({len(b.split())} words): {b[:60]}...")
    long = [s for s in re.split(r"(?<=[.!?])\s+", text) if len(s.split()) > lim["sentence"]]
    for s in long:
        say("FAIL", f"sentence too long ({len(s.split())} words): {s[:60]}...")
    for a, b in zip(bs, bs[1:]):
        if kind(a) == kind(b) == "but":
            say("WARN", f"two BUTs in a row at: {b[:50]}...")
    if not re.match(r"(?i)(you|your|if you)\b", text):
        say("WARN", 'first word is not "You", "Your" or "If you" (all nine start that way)')
    if fmt == "becomes":
        n = len(SIZE.findall(text))
        say("ok" if n >= 3 else "WARN", f"size words: {n} (measured 3 to 11)")
        say("ok" if any(LIST3.search(b) for b in bs[-5:]) else "WARN", "list of three in the last builds")
        if obj:
            tail = " ".join(words[-45:]).lower()
            say("ok" if obj.lower().split()[-1] in tail else "WARN", f'"{obj}" comes back at the end')
    v = sorted({w.lower() for w in VAGUE.findall(text)})
    if v:
        say("WARN", "cannot be filmed or adds nothing: " + ", ".join(v))
    return out, bs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script"); ap.add_argument("--format", choices=LIMITS, default="becomes")
    ap.add_argument("--wpm", type=float, default=225); ap.add_argument("--object")
    a = ap.parse_args(); text = open(a.script, encoding="utf-8").read()
    out, bs = check(text, a.format, a.wpm, a.object)
    t = 0.0
    for b in bs:
        n = len(b.split()); print(f"{t:5.1f} s  {n:2d} words  {b}"); t += n / a.wpm * 60
    print(f"\nabout {t:.0f} s at {a.wpm:.0f} words per minute\n")
    for level, msg in out:
        print(f"{level:4}  {msg}")
    sys.exit(any(level == "FAIL" for level, _ in out))


if __name__ == "__main__":
    main()
