"""ch07-01 - A map of the archive

    python ch07_gemma/01_map_embeddings.py
    -> data/out/map.html   (open it in a browser)

Every shot is 768 numbers (ch06-01). This squeezes them down to two or
three, so that shots the model finds alike land close together, and puts
each shot's thumbnail at its place. Lines join each shot to its nearest
shots. Click a thumbnail to play the shot.

    2D: drag to move, scroll to zoom
    3D: drag to turn, scroll to zoom

The squeezing is done by UMAP (pip install umap-learn). It keeps who is
near whom, not the distances: the empty space between two groups means
nothing, and another SEED gives another map of the same archive.
"""
import json
import os
import sys
import warnings
from pathlib import Path

import numpy as np
import umap

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from vlab import catalog, paths, search  # noqa: E402

warnings.filterwarnings("ignore")    # UMAP prints long notices about its own future versions

# --- settings: change these, then run again ---------------------------------
DIMS = 2              # 2 = a flat map, 3 = a cloud you can turn
THUMB = 64            # width of each thumbnail, in pixels
NEIGHBOURS = 10       # how many neighbours shape the map: small = tight clumps, large = overall shape
MIN_DIST = 0.3        # how closely alike shots may pack: 0 = on top of each other, 1 = spread out
LINES = 2             # join each shot to its N nearest shots; 0 = no lines
SEED = 42             # another number, another layout of the same archive

FILMS = None          # e.g. ["harbour", "kitchen"]: only these films (folders in data/work/)
# -----------------------------------------------------------------------------

OUT = paths.OUT / "map.html"

cat = catalog.load()
by_id = {s["id"]: s for s in cat["shots"]}
ids, M = search.shots(cat)            # one vector per shot: the mean of its stills
if FILMS:
    keep = [i for i, sid in enumerate(ids) if by_id[sid]["film"] in FILMS]
    ids, M = [ids[i] for i in keep], M[keep]
print(f"{len(ids)} shots x {M.shape[1]} numbers -> {DIMS} numbers each")

# 768 numbers -> 2 or 3 numbers per shot
xyz = umap.UMAP(n_components=DIMS, n_neighbors=min(NEIGHBOURS, len(ids) - 1),
                min_dist=MIN_DIST, metric="cosine", random_state=SEED).fit_transform(M)
xyz -= xyz.mean(axis=0)               # centre the map on 0 ...
xyz /= np.abs(xyz).max()              # ... and fit it between -1 and 1
if DIMS == 2:
    xyz = np.c_[xyz, np.zeros(len(ids))]

# lines: each shot to its nearest shots, measured on all 768 numbers
S = M @ M.T                           # how alike every pair of shots is
np.fill_diagonal(S, -1)               # a shot is not its own neighbour
links = [[i, int(j)] for i, row in enumerate(S) for j in np.argsort(-row)[:LINES]]


def link(p):
    """A file path as the page in data/out/ can reach it."""
    return Path(os.path.relpath(paths.PROJECT / p, OUT.parent)).as_posix()


points = [{"x": float(x), "y": float(y), "z": float(z), "id": sid,
           "img": link(by_id[sid]["keyframe"]), "clip": link(by_id[sid]["clip"]),
           "time": f"{by_id[sid]['start']:.1f}-{by_id[sid]['end']:.1f}s",
           "tags": ", ".join(by_id[sid].get("human_tags", [])),
           "caption": by_id[sid].get("caption", "")}
          for sid, (x, y, z) in zip(ids, xyz)]

data = json.dumps({"dims": DIMS, "thumb": THUMB, "points": points, "links": links})
paths.ensure_dirs()
OUT.write_text((Path(__file__).parent / "map_template.htm").read_text(encoding="utf-8")
               .replace("/*DATA*/null", data), encoding="utf-8")
print("->", paths.rel(OUT))
