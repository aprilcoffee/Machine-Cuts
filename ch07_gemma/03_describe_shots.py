"""ch07-03 - Gemma describes every shot

    python ch07_gemma/03_describe_shots.py
    -> a "caption" for every shot in data/work/<film>/shots.json

Gemma looks at each shot's keyframe - the picture itself, not the
numbers - and writes one sentence about it into the catalog, together
with the name of the model that wrote it. It can name things nobody
thought to search for, and also things that are not there.

Slow (seconds per shot), so every caption is saved straight away and
shots that already have one are skipped.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from vlab import catalog, llm, paths  # noqa: E402

# --- settings: change these, then run again ---------------------------------
MODEL = "gemma4:e2b"  # must be one that sees images, e.g. "gemma4:e4b" (bigger, slower, better)
STYLE = "poetic"      # how Gemma is asked: "plain", "poetic" or "tags" (see STYLES below)
REDO = False          # True = write every caption again, also the ones that exist

LIMIT = None          # e.g. 5: only the first 5 shots, to try it out
FILMS = None          # e.g. ["harbour", "kitchen"]: only these films (folders in data/work/)
# -----------------------------------------------------------------------------

# what Gemma is asked, per STYLE
STYLES = {
    "plain":  "Describe this film frame in one short factual sentence. "
              "Name what is visible: subject, place, light, colour. No interpretation.",
    "poetic": "Describe this film frame in one sentence, the way a film-maker "
              "would note it in a shot log: concrete, sensory, no adjectives you "
              "cannot see.",
    "tags":   "List 5 short lowercase tags for this film frame, comma separated, "
              "nouns and simple adjectives only. No sentence, no explanation.",
}

cat = catalog.load()
shots = [s for s in cat["shots"]
         if (REDO or not s.get("caption")) and (FILMS is None or s["film"] in FILMS)]
shots = shots[:LIMIT] if LIMIT else shots
if not shots:
    print("skip  every shot already has a caption")
    sys.exit()
print(f"{len(shots)} shots to caption")
llm.require(MODEL)
prompt = STYLES[STYLE]

for i, shot in enumerate(shots, 1):
    key = paths.PROJECT / shot["keyframe"]
    print(f"\n[{i}/{len(shots)}] {shot['id']}  ({key.name})")
    text = llm.generate(prompt, model=MODEL, images=[key], temperature=0.4)
    shot["caption"] = " ".join(text.split())
    shot["caption_model"] = MODEL                  # record who wrote it
    print("   ", shot["caption"])
    catalog.save(cat)                              # save each one: a crash costs nothing

print(f"\n{catalog.summary(cat)}")
