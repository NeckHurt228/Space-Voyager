#!/usr/bin/env python3
"""Check a story script against the measured shape of the Davee3D Shorts.

  python3 tools/story_check.py script.txt [--format becomes|hide|stuck] [--wpm 225] [--object "cardboard box"]

The limits come from ten real scripts (see .claude/skills/one-take-story-shorts/evidence.md).
"stuck" = "You are suddenly stuck in ...": its limits come from one script only, our own duck raft film.
FAIL = outside everything that was measured. WARN = allowed, but needs a reason. Exit code 1 if anything fails.
"""
import argparse, re, sys

LIMITS = {
    "becomes": dict(words=(200, 275), but=(4, 7), so=(5, 7), hook=29, beat=48, sentence=39),
    "hide": dict(words=(195, 230), but=(4, 7), so=(5, 7), hook=17, beat=46, sentence=32),
    "stuck": dict(words=(230, 290), but=(4, 7), so=(5, 8), hook=29, beat=70, sentence=39),
}
SPLIT = re.compile(r"(?i)(?:(?<=[.!?])\s+|,\s+)(?=(?:but|so)\b(?!\s+(?:big|fast|loud|mad|jealous|tall|many|much|hard)\b))")
SIZE = re.compile(r"(?i)\b(giant|huge|massive|gigantic|twice|times|bigger|biggest|taller|tallest|longest|whole|ultimate|thousand)\b")
LIST3 = re.compile(r"(?i)\b[^,.;]+,\s[^,.;]+,?\s(?:and|or)\s[^,.;]+")
VAGUE = re.compile(r"(?i)\b(amazing|awesome|incredible|beautiful|interesting|basically|actually|literally|suddenly|realize[sd]?|feel(?:s|ing)?|decide[sd]?)\b")


PAST = re.compile(r"(?i)\b(was|were|had|went|did|didn't|said|got|came|took|made|gave|fell|threw|began|told|thought|knew|ran|saw|smashed|destroyed|decided|laughed|started)\b")
CHAT = re.compile(r"(?i)\b(i|i'm|we|guys|subscribe|follow|comment|watch|wait for it|what if|imagine|meanwhile|then|after that|crazy fact)\b")


def syllables(w):
    return max(1, len(re.findall(r"[aeiouy]+", re.sub(r"e$", "", w))))


def commentary(text, fmt):
    """Does it sound like him? See commentary.md."""
    out = []; ws = re.findall(r"[a-z0-9']+", text.lower())
    sents = [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    def warn(good, msg): out.append(("ok" if good else "WARN", msg))
    one = 100 * sum(syllables(w) == 1 for w in ws) / len(ws); big = 100 * sum(syllables(w) >= 3 for w in ws) / len(ws)
    you = 100 * sum(w in ("you", "your") for w in ws) / len(ws); avg = len(ws) / len(sents); lo, hi = (14, 21) if fmt != "hide" else (10, 19)
    warn(one >= 71, f"short words: {one:.0f}% have one syllable (measured 72 to 82)")
    warn(big <= 7, f"long words: {big:.0f}% have three or more syllables (measured 1 to 6)")
    warn(you >= 6, f'"you" and "your": {you:.1f}% of words (measured 6.3 to 12.9)')
    warn(lo <= avg <= hi, f"sentence length: {avg:.0f} words on average (measured {'15 to 20' if fmt != 'hide' else '10 to 18'})")
    for name, rx in (("past tense", PAST), ("talks to the viewer or uses a filler", CHAT)):
        hit = sorted({m.lower() for m in rx.findall(text)})
        warn(not hit, f"{name}: {', '.join(hit) if hit else 'none'}")
    warn("?" not in text, "no questions" if "?" not in text else "asks a question (none measured)")
    return out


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
    hook = sum(len(b.split()) for b in bs[:first_so]) if fmt != "hide" else len(bs[0].split())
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
        say("WARN", 'first word is not "You", "Your" or "If you" (all ten start that way)')
    if fmt != "hide":
        n = len(SIZE.findall(text))
        say("ok" if n >= 3 else "WARN", f"size words: {n} (measured 3 to 11)")
        say("ok" if any(LIST3.search(b) for b in bs[-5:]) else "WARN", "list of three in the last builds")
        if obj:
            tail = " ".join(words[-45:]).lower()
            say("ok" if obj.lower().split()[-1] in tail else "WARN", f'"{obj}" comes back at the end')
    v = sorted({w.lower() for w in VAGUE.findall(text)})
    if v:
        say("WARN", "cannot be filmed or adds nothing: " + ", ".join(v))
    return out + commentary(text, fmt), bs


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
