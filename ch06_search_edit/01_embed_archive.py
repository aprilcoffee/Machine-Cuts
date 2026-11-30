"""ch06-01 - Turn every shot into numbers

    python ch06_search_edit/01_embed_archive.py
    python ch06_search_edit/01_embed_archive.py --frames 5     # 5 stills per shot
    python ch06_search_edit/01_embed_archive.py --redo         # every film again
    -> data/work/<film>/embeddings.npy + embeddings.json + embeddings.csv

For every shot: take a few stills (the rule is in vlab/frames.py) and
turn each into 768 numbers. Every still keeps its own row - nothing is
averaged here. Searching is then one multiplication against that table,
and a shot scores as well as its best still (vlab/search.py).

Averaging the stills would be a decision made too early: from the stills
you can always compute the mean, from the mean you can never get the
stills back. A twenty-second take has more than one thing in it.

A film is skipped if its vectors are up to date and were made with the
same model and the same --frames.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from vlab import catalog, cli, embed, footage, frames, paths  # noqa: E402

N = cli.flag("--frames", 3, int)    # stills per shot
REDO = cli.has("--redo")

cat = catalog.load()

for film in cat["films"]:
    work = paths.WORK / film
    npy, meta = work / "embeddings.npy", work / "embeddings.json"
    shots = [s for s in cat["shots"] if s["film"] == film]
    ids = [s["id"] for s in shots]

    # skip if nothing changed since last time
    if not REDO and footage.done(npy, work / "cuts.json") and meta.exists():
        old = json.loads(meta.read_text())
        if old.get("shots") == ids and old["frames"] == N and old["model"] == embed.MODEL:
            print(f"skip  {film}")
            continue

    print(f"\n{film}: {len(shots)} shots · {N} still(s) each = {len(shots) * N} images")
    vecs, rows = [], []                        # rows: which shot each row is
    for i, shot in enumerate(shots, 1):
        stills = frames.frames_for(cat, shot, N)
        v = embed.encode_images(stills)        # (n, 768), already normalised
        vecs.append(v)
        rows += [shot["id"]] * len(stills)
        at = ", ".join(f"{t:.1f}s" for t in frames.times_for(shot, N))
        print(f"  [{i}/{len(shots)}] {shot['id']}  sampled at {at}")

    arr = np.concatenate(vecs).astype("float32")
    np.save(npy, arr)
    meta.write_text(json.dumps(
        {"model": embed.MODEL, "frames": N, "shots": ids, "ids": rows}, indent=2))
    # the same numbers as a spreadsheet: one row per still, shot id first
    with open(work / "embeddings.csv", "w", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        out.writerow(["id"] + list(range(arr.shape[1])))
        for shot_id, v in zip(rows, arr):
            out.writerow([shot_id] + [f"{x:.6f}" for x in v])

    print(f"\n  the embedding: {arr.shape[0]} stills x {arr.shape[1]} numbers ({len(shots)} shots)")
    print(f"  first row ({rows[0]}): {np.round(arr[0, :6], 4)} ...")
    print("  ->", paths.rel(npy), " (the numbers)")
    print("  ->", paths.rel(meta), " (which shot each row is)")
    print("  ->", paths.rel(work / "embeddings.csv"), " (the same, to open in a spreadsheet)")
