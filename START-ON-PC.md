# First time on the user's own Windows PC

For Claude, in a Local session in the folder "3D animations". Do this once, in this order, and report in plain words after every step.
The user is not a programmer: no commands for them, one question at a time, no jargon.

1. **Right computer?** It has to be Windows with the RTX 4060 Ti. In a cloud container: stop and say so.
2. **Project in place?** `CLAUDE.md`, `.claude/`, `blender/` and `tools/` must lie directly in this folder, not one folder deeper. Folder was not empty? Nothing in it may be deleted or overwritten. With git: `git init`, `git remote add origin ...`, `git fetch`, then check out the default branch. Without git: download the zip of the default branch and unpack it here.
3. **Read** `CLAUDE.md` and then the whole skill `.claude/skills/one-take-story-shorts/` (`SKILL.md`, `what-the-user-taught.md`, `making-the-film.md`, `fixing.md`). In this first session the skill is not in your list yet, so open the files yourself. From the next session on it is there.
4. **`python .claude/skills/one-take-story-shorts/scripts/story3d.py doctor`**. On Windows `python3` is often only a link to the store: use `python` or `py`. No Python at all? That is the first thing to ask for.
5. **Install what is missing, after one question** that lists everything with its size: Python, Blender, ffmpeg, the Python packages. If the user dragged "Blender-Kit-1-Setup" in, its installer may be used: read it first. After installing, a program is often only found in a new terminal. `doctor` must be all ok in the end, and the graphics card line must name the RTX, not the processor.
6. **`data`** fetches the people and paints the surfaces (about 400 MB, about a minute).
7. **`speed`** measures. Tell the user two numbers: seconds per picture, and hours for a one-minute film. Show them the sheet with 1 and 16 samples if both were made, and say which one you would take and why.
8. **Duck film, so that it can be repaired here:** ask for `duck-raft-full-v3e.mp4` and the zip with voice and sounds (both were sent in the cloud session). They go into `work/duck-raft/` as written in `fixing.md`. Then `status --film blender/ducks` and `where 0:23 --film blender/ducks`. Skip this if the user does not want it now.
9. **One real repair as a test:** `fix s4:300-302 --film blender/ducks`, look at the before and after sheet, then `film` and `check`, then `undo s4:300-302` and `film`. Without the duck files: `new "test"` and `stills s1:1,30,60 --film films/test`.
10. **Say that it works, or what does not**, and ask for the next topic.

**Honest note:** every command was tested on Linux, also from a fresh download, in a folder with a space and Russian letters, and with the way Windows starts side programs. On Windows itself nothing was ever run. So expect one or two small faults in steps 4 to 9. Repair them in the program (not around it), commit, and push if GitHub allows it, so the cloud copy gets better too. Could not push? Tell the user that the repair is only on this PC.
