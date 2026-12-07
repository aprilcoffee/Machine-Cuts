# Week 7 · ch07 · A map of the archive, and a model that writes

| script | what it does |
|---|---|
| `01_map_embeddings.py` | every shot's 768 numbers squeezed to 2 or 3 → a map of thumbnails you can click, `data/out/map.html` |
| `02_hello_gemma.py` | a language model on your own machine answers `PROMPT` |
| `03_describe_shots.py` | Gemma looks at each keyframe and writes a caption into the catalog |

`01` needs the embedding from ch06 (`ch06_search_edit/01_embed_archive.py`).
`02` and `03` need Ollama. Every script has its settings at the top: edit
them, run again.

## Install

```bash
pip install -r requirements.txt     # adds umap-learn, for 01
```

Ollama is a program, not a pip package. Install it from
<https://ollama.com> (already have it? update it: Gemma 4 needs a recent
version), then download the model once, several GB, at home:

```bash
ollama pull gemma4:e2b
ollama list                         # check it's there
```

`gemma4:e2b` is the smallest Gemma 4; it writes and also sees images. To
try another model, `ollama pull` it and change `MODEL` at the top of `02`
or `03`.

## 01 · The map

Open `data/out/map.html` in a browser. Shots the model finds alike land
close together; each grey line joins a shot to one of its nearest shots,
measured on all 768 numbers. Click a thumbnail to play the shot, with your
tags from ch04 and Gemma's caption from 03 next to it.

- 2D: drag to move, scroll to zoom
- 3D: drag to turn, scroll to zoom

The page itself is `ch07_gemma/map_template.htm`; the script only fills in the
numbers.

| setting | |
|---|---|
| `DIMS` | `2` = a flat map, `3` = a cloud you can turn |
| `THUMB` | width of each thumbnail, in pixels |
| `NEIGHBOURS` | small = tight clumps, large = the overall shape |
| `MIN_DIST` | how closely alike shots may pack |
| `LINES` | lines from each shot to its N nearest; `0` = none |
| `SEED` | another number, another layout of the same archive |
| `FILMS` | only these films; `None` = all |

The map keeps who is near whom, not the distances. The empty space between
two groups means nothing, and a long line means the map had to tear two
neighbours apart. Each shot is one point here: the mean of its stills.

## 02 · Hello Gemma

Nothing leaves your laptop: "calling an AI" is sending a bit of JSON to a
program on your own machine (`localhost:11434`). The script writes that
request out in full once.

## 03 · Gemma describes the shots

Gemma looks at the keyframe itself, not the numbers, and writes one
sentence per shot into `shots.json` as `caption`, with the model's name.

| setting | |
|---|---|
| `MODEL` | which Gemma looks; it must be one that sees images |
| `STYLE` | `"plain"`, `"poetic"` or `"tags"`: the three prompts are in `STYLES` |
| `REDO` | `True` writes every caption again |
| `LIMIT` | only the first N shots, to try it out; `None` = all |
| `FILMS` | only these films; `None` = all |

It takes seconds per shot on a laptop, so try `LIMIT = 5` first. Every
caption is saved at once; run it again and it carries on where it stopped.

Gemma will describe things that are not in the picture. The column is
called `caption`, not `truth`. Put its words next to the ones you wrote in
ch04.

## When it breaks

| symptom | fix |
|---|---|
| `No module named 'umap'` | `pip install umap-learn` |
| `no vectors yet` | run `ch06_search_edit/01_embed_archive.py` |
| `Ollama is not running` | open the Ollama app, or `ollama serve` |
| `gemma4:e2b has not been pulled yet` | `ollama pull gemma4:e2b` |
| Ollama says it does not know `gemma4` | update Ollama |
| very slow | that is normal on a CPU: `LIMIT = 5` |

## Homework

Find three shots where Gemma's caption and your own tags from ch04 do not
agree. One sentence each: who is right, and how do you know?
