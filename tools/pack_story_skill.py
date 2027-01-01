#!/usr/bin/env python3
"""Packs the skill one-take-story-shorts with everything it needs into one file that works without this repository.

  python3 tools/pack_story_skill.py OUT_FOLDER     -> OUT_FOLDER/one-take-story-shorts.skill (a zip) and the folder beside it

The repository stays the living copy: corrections are written there. Pack again after changes."""
import fnmatch, os, shutil, subprocess, sys, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NAME = "one-take-story-shorts"
TAKE = [("blender/checkpoint", "engine/checkpoint"), ("blender/ducks", "engine/ducks"), ("blender/fonts", "engine/fonts"), ("blender/STYLE-CARD.md", "engine/STYLE-CARD.md"), ("tools/story_check.py", "engine/tools/story_check.py"), ("stories", "engine/stories")]
SKIP = ["*.jpg", "*.pyc", "*/work/*.sh", "*/work/queue*", "*/duck_cache/*"]


def main():
    out = os.path.abspath(sys.argv[1]); d = os.path.join(out, NAME)
    if os.path.exists(d): shutil.rmtree(d)
    files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
    for a, b in [(f".claude/skills/{NAME}", ""), *TAKE]:
        for f in files:
            if (f == a or f.startswith(a + "/")) and not any(fnmatch.fnmatch(f, s) for s in SKIP) and os.path.exists(os.path.join(ROOT, f)):
                t = os.path.normpath(os.path.join(d, b, os.path.relpath(f, a))) if f != a else os.path.join(d, b); os.makedirs(os.path.dirname(t), exist_ok=True); shutil.copy2(os.path.join(ROOT, f), t)
    z = os.path.join(out, NAME + ".skill"); n = 0
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as q:
        for r, _, L in sorted(os.walk(d)):
            for f in sorted(L): p = os.path.join(r, f); q.write(p, os.path.relpath(p, out).replace(os.sep, "/")); n += 1
    print(f"{z}: {n} files, {os.path.getsize(z) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
