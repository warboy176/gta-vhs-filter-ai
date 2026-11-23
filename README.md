<img src="cover.png" alt="gta-vhs-filter-ai" width="100%">

# gta-vhs-filter-ai

**A free, open-source VHS filter for game footage — no subscription, no paid API.**

An Instagram post from @bennett.spooner showed GTA footage run through Higgsfield's "VHS tape" look and used it to push a 65%-off annual plan. The look itself — scanlines, chromatic aberration, static, flicker — is a well-known analog-signal effect that OpenCV can do locally in seconds. This repo does that part for free, plus an optional small-LLM-generated camcorder label burned into the corner, so you can see exactly what it's doing to your video instead of trusting a black box.

## What it does

- Reads any video file frame-by-frame with OpenCV.
- Applies four analog-TV effects per frame: scanlines, red/blue channel chromatic aberration, blurred signal noise, and brightness flicker. Strength is one `--intensity` dial from 0.0 (off) to 1.0 (heavy).
- Burns a short camcorder-style label (e.g. `BE KIND, REWIND`) into the bottom-left corner. By default it's picked from a canned list; pass `--use-llm` to have a local Ollama model (or any OpenAI-compatible endpoint) write one instead.
- Ships a synthetic dusk-street demo scene generator, so you can see the filter work without needing real GTA footage.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Try it on the built-in demo clip — no video file needed:
python3 main.py --demo --intensity 0.7

# Run it on your own clip:
python3 main.py --input my_clip.mp4 --output my_clip_vhs.mp4 --intensity 0.8

# Optional: let a local Ollama model write the on-screen label
ollama pull llama3.2
python3 main.py --input my_clip.mp4 --use-llm
```

Env vars `FORGE_ENDPOINT`, `FORGE_MODEL`, `FORGE_API_KEY` point `--use-llm` at any OpenAI-compatible chat endpoint; they default to a local Ollama server.

## What it is not

- Not a diffusion model repainting your frames. There's no Stable Diffusion, no GPU required, no "AI reimagines your footage" magic — it's deterministic image processing, the same category of trick real VHS-filter plugins use.
- Not a GTA-specific tool. It never touches game assets or Rockstar IP; it operates on whatever video file you point it at.
- Not a video capture or recording tool. You still need your own footage (or use `--demo`).
- The only "AI" piece is optional and cosmetic: the on-screen label text. Turn it off and nothing here needs a model at all.

## The honest limits

- Processes video frame-by-frame in Python/OpenCV — expect roughly real-time-ish speed on short clips, not instant on long ones.
- `--use-llm` needs a running OpenAI-compatible endpoint (Ollama by default); if it's unreachable or the reply is malformed or non-ASCII, it silently falls back to a canned label rather than failing.
- The noise and flicker effects use randomness, so output is not frame-for-frame reproducible between runs.
- No audio processing — video only.
- The demo scene is synthetic shapes, not real gameplay; it exists so the repo is reproducible without any copyrighted footage.

## How it fits together

| File | Role |
|---|---|
| `main.py` | CLI entry point: argument parsing, wires the demo generator, label picker, and pipeline together. |
| `vhs_pipeline.py` | The actual filter: scanlines, chromatic aberration, noise, flicker, label burn-in. |
| `utils.py` | Video I/O helpers and the synthetic demo-scene generator. |
| `llm_label.py` | Optional LLM call for the on-screen label, with parsing/validation and an offline canned fallback. |
| `config.py` | Env-var driven defaults (paths, intensity, LLM endpoint). |
| `selftest.py` | End-to-end test: generates a clip, runs the filter, checks pixels actually changed, checks intensity=0 is a no-op, checks label parsing against a canned reply. |

Built by Warboy. Free, and it stays free.
