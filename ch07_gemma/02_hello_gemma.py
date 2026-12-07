"""ch07-02 - A language model on your own machine

Once:
    1. install Ollama from https://ollama.com
    2. ollama pull gemma3:4b        (about 3.3 GB)

    python ch07_gemma/02_hello_gemma.py

Lists the models on this machine, then sends Gemma the text in PROMPT
and prints the answer as it arrives. Edit PROMPT and run again. "Calling an AI" here is just sending a
bit of JSON to a program on your own laptop (localhost:11434) - no
cloud, no account, nothing leaves the drive.
"""
import json
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from vlab import llm  # noqa: E402

# --- settings: change these, then run again ---------------------------------
MODEL = "gemma3:4b"   # any model `ollama list` shows, e.g. "gemma3:1b" (faster), "gemma3:12b" (slower, better)
PROMPT = ("In three sentences, describe what a film editor actually does. "
          "Write it for an art student, no jargon.")
TEMPERATURE = 0.7     # 0 = the same answer every time, 1 = looser
# -----------------------------------------------------------------------------

if not llm.is_up():
    raise SystemExit("Ollama is not responding on :11434\n"
                     "  open the Ollama app (or run `ollama serve`), then try again.")

print("models on this machine:")
for m in llm.models():
    print("  -", m)
llm.require(MODEL)

print(f"\ngenerating with {MODEL} (streaming):\n")

# the whole request, written out once. In 03, vlab/llm.generate() does this.
payload = {
    "model": MODEL,
    "prompt": PROMPT,
    "stream": True,
    "options": {"temperature": TEMPERATURE},
}
with requests.post(f"{llm.HOST}/api/generate", json=payload,
                   stream=True, timeout=600) as r:
    r.raise_for_status()
    for line in r.iter_lines():
        if line:
            chunk = json.loads(line)
            print(chunk.get("response", ""), end="", flush=True)
            if chunk.get("done"):
                break
print()
