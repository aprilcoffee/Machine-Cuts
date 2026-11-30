"""ch06-03 - Cut the most ice-cream footage

    python ch06_search_edit/03_auto_edit.py
    -> data/out/edits/edit_<query>.mp4   one video per query

For every sentence in QUERIES: search, take the best shots, join them
into one video, best first. Everything you can change is in the settings
below: edit them and run again.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from vlab import catalog, ff, paths, search  # noqa: E402

# --- settings: change these, then run again ---------------------------------
QUERIES = [           # one edit per sentence, run one after the other
    "ice cream",
    "a red car",
]
TOP = 5               # how many of the best shots go into each edit
BURN = False          # True = write shot id and score into the picture (slower)

SECONDS = None        # e.g. 20: instead of TOP, take shots until the edit is this long
FILMS = None          # e.g. ["harbour", "kitchen"]: only these films (folders in data/work/)
# -----------------------------------------------------------------------------

cat = catalog.load()
paths.ensure_dirs(paths.OUT / "edits")
tmp = paths.WORK / "_edit_parts"       # where the BURN copies are made, then removed

for query in QUERIES:
    results = search.rank(cat, query)  # every shot as (shot, score), best first
    if FILMS:
        results = [(s, sc) for s, sc in results if s["film"] in FILMS]
    if not results:
        raise SystemExit(f"nothing found - are {FILMS} the names of films in data/work/?")

    # take shots from the top of the ranking until TOP or SECONDS is reached
    picked, total = [], 0.0            # the chosen shots, and their length in seconds
    for shot, score in results:
        if SECONDS and total >= SECONDS:            # long enough
            break
        if not SECONDS and len(picked) >= TOP:      # enough shots
            break
        picked.append((shot, score))
        total += shot["duration"]

    print(f'\nquery "{query}" -> {len(picked)} shots, {total:.1f}s total')
    for shot, score in picked:
        print(f"  {shot['id']:<28} {score:.4f}  {shot['duration']:.2f}s")

    # the clips to join (with BURN: copies with text on them)
    clips = []                         # the video files to join, in order
    for shot, score in picked:
        src = paths.PROJECT / shot["clip"]
        if BURN:
            dst = tmp / f"{len(clips):03d}.mp4"
            ff.burn_text(src, dst, f"{shot['id']}  {score:.3f}")
            clips.append(dst)
        else:
            clips.append(src)

    # the file name comes from the sentence: "ice cream" -> edit_ice_cream.mp4
    slug = re.sub(r"[^a-z0-9]+", "_", query.lower()).strip("_") or "edit"
    dst = paths.OUT / "edits" / f"edit_{slug}.mp4"
    ff.concat(clips, dst)
    for p in tmp.glob("*.mp4"):
        p.unlink()
    print(f"-> {paths.rel(dst)}  ({ff.info(dst)['duration']:.1f}s)")
