"""words_full.py transcript.json out.json : one caption per spoken word, with the real time. The first word of a sentence is moved to where the voice really starts."""
import sys, json, re
START = {4: 5.40, 7: 8.25, 12: 13.10, 16: 16.60, 20: 21.20, 23: 23.50, 25: 25.60, 30: 31.10, 34: 34.70, 38: 39.05, 44: 45.20, 48: 48.95}
W = [(w["word"].strip(), float(w["start"]), float(w["end"])) for w in json.load(open(sys.argv[1]))["words"]]; out = []
for i, (w, s, e) in enumerate(W):
    if i and re.sub(r"\W", "", w).lower() == re.sub(r"\W", "", W[i - 1][0]).lower(): continue       # speech recognition sometimes hears the last word of a sentence twice
    t = s
    if w in ("So", "But", "Now", "You", "Every", "He", "And") and i and int(s) in START and START[int(s)] > s: t = START[int(s)]
    if w == "your" and abs(s - 63.60) < .05: t = 63.88
    out.append([round(t, 2), re.sub(r"[.,!?]", "", w)])
for o in out:
    if 47.1 < o[0] < 48.9: o.append(.085)                  # the SQUEAK! signs hang where the caption is: these words sit lower
for i in range(1, len(out)): out[i][0] = max(out[i][0], out[i - 1][0] + .06)
json.dump(out, open(sys.argv[2], "w")); print(len(out), "words;", " ".join(f"{t:.2f}:{w}" for t, w, *_ in out if w in ("So", "But", "Now", "You", "Every", "He")))
