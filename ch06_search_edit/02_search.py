"""ch06-02 - Search all your footage with a sentence

    python ch06_search_edit/02_search.py "ice cream"
    python ch06_search_edit/02_search.py "someone walking away at night" --top 10
    python ch06_search_edit/02_search.py "a crowd" --film harbour

Turns your sentence into numbers and ranks every shot of every film by
how close it is. The core is one line in vlab/search.py:

    scores = shot_vectors @ sentence_vector

There is always a first place - even if there is no ice cream anywhere.
The model answers "more like", not "is".
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from vlab import catalog, cli, search  # noqa: E402

args = cli.positionals()
QUERY = args[0] if args else "ice cream"
TOP = cli.flag("--top", 8, int)
FILM = cli.flag("--film", None)

cat = catalog.load()
results = search.rank(cat, QUERY)
if FILM:
    results = [(s, sc) for s, sc in results if s["film"] == FILM]
if not results:
    raise SystemExit(f"nothing found - is '{FILM}' the name of a film?")

print(f'\nquery: "{QUERY}"  ·  {len(results)} shots ranked\n')
lo = min(s for _, s in results)
hi = max(s for _, s in results)
for shot, score in results[:TOP]:
    # the bar is scaled to this list only - the raw score means little on its own
    norm = (score - lo) / (hi - lo + 1e-9)
    bar = "#" * int(norm * 30)
    mine = ", ".join(shot.get("human_tags", []))       # your words from ch04
    print(f"  {score:.4f} |{bar:<30}| {shot['id']:<28} "
          f"{shot['start']:7.2f}-{shot['end']:7.2f}s  {mine}")
