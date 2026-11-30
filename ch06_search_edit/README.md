# Week 6 · ch06 · Search and edit with a sentence

Until now footage could only be found by file name and timecode. From
here you can ask: where is the most ice-cream-like footage in all of
this?

| script | what it does |
|---|---|
| `01_embed_archive.py` | every shot of every film → the embedding, `data/work/<film>/embeddings.npy` (+ `.csv`) |
| `02_search.py "..."` | rank every shot by a sentence, in the terminal |
| `03_auto_edit.py` | for each sentence, join the best shots into a video → `data/out/edits/` |

Run `01` first. Run it again after adding a film: only the new film is
embedded. Sentences go in exactly as you type them.

## 01 · The embedding

The model cannot watch a shot, only stills. `01` takes 3 per shot, spread
over the middle 80% of the shot (the rule is in `vlab/frames.py`; change
it with `--frames 5`). To see them:

```bash
python ch03_shots/04_keyframe_sheet.py --frames 3
```

Each still becomes 768 numbers, one row of `embeddings.npy`.
`embeddings.json` next to it says which shot each row belongs to.
`embeddings.csv` holds the same numbers with the shot id in the first
column, to open in a spreadsheet; the scripts read the `.npy`. Nothing
is averaged: a shot scores as well as its best still. A shot whose stills
all miss the moment can never be found.

## 02 · Search

```bash
python ch06_search_edit/02_search.py "ice cream"
python ch06_search_edit/02_search.py "a crowd" --top 10 --film harbour
```

The whole search is one line in `vlab/search.py`:

```python
scores = E @ q      # E: every still (n, 768)   q: the sentence (768,)
```

No video is analysed again, which is why it is instant.

- **There is always a first place**, even for something that is not in
  your footage. The model answers "more like", not "is".
- The score only means something inside one ranking.

## 03 · Auto edit

Edit the settings at the top of `03_auto_edit.py`, then run it:

```bash
python ch06_search_edit/03_auto_edit.py
```

| setting | |
|---|---|
| `QUERIES` | a list of sentences; one edit each, run one after the other |
| `TOP` | the best N shots per edit |
| `SECONDS` | or: keep taking shots until the edit is this long; `None` = use `TOP` |
| `FILMS` | only these films, a list like `["harbour", "kitchen"]`; `None` = all |
| `BURN` | `True` writes shot id and score into the picture |

The shots are joined best first. `BURN` draws the label as a small image
with Pillow and lays it over the video with ffmpeg.

## When it breaks

| symptom | fix |
|---|---|
| `no vectors yet` | run `01_embed_archive.py` |
| dimension error after changing the model | `01_embed_archive.py --redo` |
| `nothing found` with a film name | check the folder name in `data/work/` |
| black bars in the edit | films of different shapes, fitted into the first clip's frame |
| a query in another language returns noise | the model is mostly English |

## Homework

Cut one edit from your own footage with `03`. Hand in the video, its
settings, and one sentence about a shot the machine got wrong that you
decided to keep.
